"""The mentor agent: prompt, tool loop, and a no-LLM fallback for local demos."""

from __future__ import annotations

import json
import os
import threading
from datetime import date, datetime, timezone

from . import extract, memory
from .agents import AGENTS, resolve_agent, route_message
from .tools import (
    _match_org,
    find_alumni,
    github_user_summary,
    proposal_context,
    recommend_orgs,
)

STAGES = {"beginner", "intermediate", "final"}

TOOL_DEFS = [
    {
        "type": "function",
        "function": {
            "name": "recommend_orgs",
            "description": "Rank the curated GSoC organizations by skill fit and live GitHub activity (starter issues, merged PRs, recent pushes).",
            "parameters": {
                "type": "object",
                "properties": {
                    "skills": {"type": "array", "items": {"type": "string"}, "description": "Languages, frameworks, or technologies the student knows"},
                    "interests": {"type": "string", "description": "Free-text interests or domains"},
                    "stage": {"type": "string", "enum": ["beginner", "intermediate", "final"]},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 10},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_alumni",
            "description": "Find recent GSoC contributors (alumni) from the curated orgs to reach out to.",
            "parameters": {
                "type": "object",
                "properties": {
                    "org": {"type": "string", "description": "Organization name, GSoC slug, or GitHub handle"},
                    "technology": {"type": "string", "description": "Technology or topic keywords"},
                    "year": {"type": "integer", "description": "GSoC program year (2024, 2025, 2026)"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 15},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "proposal_context",
            "description": "Return the GSoC proposal guide plus the org's tech tags, recent GSoC projects, and recent alumni examples.",
            "parameters": {
                "type": "object",
                "properties": {
                    "org": {"type": "string", "description": "Organization name, GSoC slug, or GitHub handle"},
                    "idea": {"type": "string", "description": "The student's project idea or draft topic"},
                },
                "required": ["org"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "remember",
            "description": "Append a durable fact about the student to their memory file.",
            "parameters": {
                "type": "object",
                "properties": {"note": {"type": "string"}},
                "required": ["note"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a concrete next-step task to the student's memory task list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Short imperative task"},
                    "due": {"type": "string", "description": "YYYY-MM-DD, omit if unknown"},
                    "link": {"type": "string", "description": "Related issue or PR URL, omit if none"},
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task in the student's memory task list as done (by task title or id).",
            "parameters": {
                "type": "object",
                "properties": {"task": {"type": "string", "description": "Task title or id"}},
                "required": ["task"],
            },
        },
    },
]

TOOL_BY_NAME = {t["function"]["name"]: t for t in TOOL_DEFS}

_gh_cache: dict[str, dict] = {}


def _github_summary(username: str) -> dict:
    key = username.strip().lstrip("@").lower()
    if not key:
        return {}
    if key not in _gh_cache:
        _gh_cache[key] = github_user_summary(username)
    return _gh_cache[key]


MEMORY_GUIDANCE = """
Use the student's memory file below for personalisation: Goals & constraints, Tasks, Current state,
People, Mentor notes, Open questions, Session notes, and the GitHub snapshot.
- Ground next-step recommendations in their open tasks, goals, deadlines and recent GitHub activity.
- Never re-ask facts already in memory. Keep replies concise.
"""

_gh_synced: set[tuple[str, str]] = set()


def _memory_context(user_id: str, github: str) -> tuple[str, dict]:
    memory.ensure(user_id)
    gh = _github_summary(github) if github else {}
    if gh and not gh.get("error"):
        username = gh.get("username", github)
        today = date.today().isoformat()
        lines = [
            f"- Name: {gh.get('name')} (@{username})",
            f"- Public repos: {gh.get('public_repos')} · followers: {gh.get('followers')}",
            f"- Top languages: {', '.join(gh.get('languages') or []) or 'unknown'}",
            f"- Repos pushed in last 30d: {gh.get('active_repos_30d')}",
            f"- Merged PRs (all-time, GitHub-wide): {gh.get('merged_prs_total')}",
        ]
        recent_prs = gh.get("recent_prs") or []
        if recent_prs:
            lines.append("- Recent PRs:")
            for pr in recent_prs[:6]:
                state = pr.get("state") or "open"
                repo = pr.get("repo") or ""
                title = pr.get("title") or ""
                url = pr.get("url") or ""
                lines.append(f"  - [{state}] {repo}: {title}" + (f" ({url})" if url else ""))
        snapshot = "\n".join(lines)
        memory.set_section(user_id, "GitHub snapshot", snapshot)
        fields: dict = {
            "github": username,
            "last_github_sync": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        }
        if not memory.get_list(user_id, "languages") and gh.get("languages"):
            fields["languages"] = gh["languages"]
        if gh.get("active_repos_30d"):
            fields["last_active"] = today
        memory.set_fields(user_id, **fields)
        sync_key = (user_id, username)
        if sync_key not in _gh_synced:
            _gh_synced.add(sync_key)
            memory.append_event(
                user_id,
                "github_sync",
                github=username,
                languages=gh.get("languages") or [],
                active_repos_30d=gh.get("active_repos_30d"),
                merged_prs_total=gh.get("merged_prs_total"),
                recent_prs=len(recent_prs),
            )
    return memory.load(user_id), gh


def _maybe_extract(user_id: str, message: str, reply: str) -> None:
    if not os.getenv("GEMINI_API_KEY", "").strip():
        return
    text = (message or "").strip()
    if len(text) < 8 or text.lower() in {"hi", "hello", "hey", "thanks", "thank you", "ok", "okay", "cool", "yes", "no"}:
        return
    try:
        delta = extract.extract_chat_delta(memory.load(user_id), text, reply)
        if delta:
            summary = memory.apply_delta(user_id, delta, source="chat")
            if any(summary.get(k) for k in ("facts", "bullets", "tasks_added", "tasks_updated", "people")):
                memory.append_event(user_id, "chat_extracted", summary=summary)
    except Exception:  # noqa: BLE001
        pass


def _schedule_extract(user_id: str, message: str, reply: str) -> None:
    threading.Thread(target=_maybe_extract, args=(user_id, message, reply), daemon=True).start()


def _as_list(value) -> list[str]:
    if isinstance(value, list):
        return [str(v) for v in value if str(v).strip()]
    if isinstance(value, str) and value.strip():
        return [part.strip() for part in value.split(",") if part.strip()]
    return []


def _as_str(value) -> str:
    if isinstance(value, list):
        return " ".join(str(v) for v in value)
    return str(value or "")


def _run_tool(user_id: str, name: str, args: dict) -> object:
    if not isinstance(args, dict):
        args = {}
    if name == "recommend_orgs":
        try:
            limit = int(args.get("limit") or 5)
        except (TypeError, ValueError):
            limit = 5
        return recommend_orgs(
            skills=_as_list(args.get("skills")),
            interests=_as_str(args.get("interests")),
            stage=_as_str(args.get("stage")) or "beginner",
            limit=limit,
        )
    if name == "find_alumni":
        try:
            year = int(args["year"]) if args.get("year") else None
        except (TypeError, ValueError):
            year = None
        try:
            limit = int(args.get("limit") or 5)
        except (TypeError, ValueError):
            limit = 5
        return find_alumni(
            org=_as_str(args.get("org")),
            technology=_as_str(args.get("technology")),
            year=year,
            limit=limit,
        )
    if name == "proposal_context":
        return proposal_context(org=_as_str(args.get("org")), idea=_as_str(args.get("idea")))
    if name == "add_task":
        merged = memory.add_task(
            user_id,
            _as_str(args.get("title")),
            _as_str(args.get("due")) or None,
            _as_str(args.get("link")) or None,
        )
        return {"ok": True, **merged}
    if name == "complete_task":
        ok = memory.set_task_status(user_id, _as_str(args.get("task")), "done")
        return {"ok": ok}
    if name == "remember":
        memory.append_note(user_id, _as_str(args.get("note")))
        return {"ok": True}
    return {"error": f"unknown tool {name}"}


def _fallback(user_id: str, stage: str, message: str, gh: dict) -> str:
    skills = gh.get("languages") if gh and not gh.get("error") else []
    skills = skills or []
    if stage == "beginner":
        recs = recommend_orgs(skills=skills, interests=message, stage="beginner", limit=5)
        lines = ["Here are 5 active orgs that fit where you are right now:\n"]
        for i, r in enumerate(recs, 1):
            lines.append(
                f"{i}. **{r['name']}** (`{r['github']}`) — {r['why']}."
            )
            for issue in r["starter_issues"][:2]:
                lines.append(f"   - [{issue['title']}]({issue['url']}) · {issue['repo']}")
        lines.append(
            "\n**Next step:** pick one org, read its contributing guide, and comment on one starter issue."
        )
        return "\n".join(lines)

    if stage == "intermediate":
        target = _match_org(message)
        people = find_alumni(
            org=target["github"] if target else "", technology="" if target else message, limit=6
        )
        if not people:
            return (
                "Tell me the org or technology you're targeting (e.g. `Django`, `Rust`, `machine learning`) "
                "and I'll find recent GSoC contributors to reach out to."
            )
        lines = ["Recent GSoC contributors you can learn from / reach out to:\n"]
        for p in people:
            lines.append(
                f"- **{p['name']}** ({p['year']}, {p['org']}) — *{p['project']}* "
                f"· [LinkedIn search]({p['linkedin_search']}) · [GitHub search]({p['github_search']})"
            )
        p0 = people[0]
        lines.append(
            f"\n**Draft outreach:**\n> Hi {p0['name']}, I'm working toward GSoC with {p0['org']} and "
            f"found your {p0['year']} project \"{p0['project']}\". I'm starting with [issue area]. "
            "Would you be open to sharing what helped you most when you were getting started?"
        )
        lines.append(
            "\n(Only public GSoC archive data is used — no private emails are stored.)"
        )
        return "\n".join(lines)

    target = _match_org(message)
    ctx = proposal_context(org=target["github"] if target else "", idea=message)
    guide = ctx["guide"]
    org_line = ""
    if ctx["org"]:
        org_line = (
            f"\n**{ctx['org']['name']}** focuses on: {', '.join(ctx['org']['tech_tags'][:6])}. "
            f"Recent GSoC project titles: {', '.join(ctx['org']['recent_gsoc_projects'][:3])}."
        )
    return (
        "Here's the proposal playbook to follow this month:\n"
        f"{org_line}\n\n"
        "**This-month plan**\n"
        "- Week -4: contribute (1 merged PR) + shortlist an idea\n"
        "- Week -3: discuss the idea with mentors, collect feedback\n"
        "- Week -2: first full draft using the section list below\n"
        "- Week -1: revise timeline + deliverables with mentor feedback\n"
        "- Deadline week: submit early\n\n"
        "**Proposal sections**: title/contact, abstract, problem/motivation, current state, "
        "proposed solution, deliverables, week-by-week timeline, testing & docs, about me, "
        "communication, post-GSoC.\n\n"
        "**Top 3 fixes**: (1) map every deliverable to a timeline week, (2) add buffer weeks, "
        "(3) cite real issues/files/PRs from the repo.\n\n"
        "Ask me to critique your draft or expand any section. Full guide:\n\n"
        + guide
    )


def run_turn(
    user_id: str,
    message: str,
    history: list[dict] | None = None,
    github: str = "",
    agent: str = "mentor",
    stage: str | None = None,
) -> dict:
    requested = resolve_agent(agent, stage)
    message = (message or "").strip()
    if not message:
        return {
            "reply": "What are you stuck on right now — or what's your next goal?",
            "agent_used": requested,
            "routed_from": None,
        }

    target = requested
    routed_from = None
    if requested == "mentor":
        routed = route_message(message)
        if routed != "mentor":
            target, routed_from = routed, "mentor"

    cfg = AGENTS[target]
    fb_stage = cfg["fallback_stage"]

    memory_text, gh = _memory_context(user_id, github)
    memory.set_fields(user_id, stage=fb_stage, github=github or "")

    def result(reply: str) -> dict:
        _schedule_extract(user_id, message, reply)
        return {"reply": reply, "agent_used": target, "routed_from": routed_from}

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return result(_fallback(user_id, fb_stage, message, gh))

    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=api_key,
            base_url=os.getenv(
                "GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
            ),
        )
        model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        system = (
            cfg["prompt"]
            + MEMORY_GUIDANCE
            + f"\nStudent GitHub: {github or 'not provided'}\n"
            + (f"\n<user_memory>\n{memory_text}\n</user_memory>\n" if memory_text else "")
        )
        tools = [TOOL_BY_NAME[n] for n in cfg["tools"] if n in TOOL_BY_NAME]
        messages: list[dict] = [{"role": "system", "content": system}]
        for h in (history or [])[-8:]:
            if h.get("role") in {"user", "assistant"} and h.get("content"):
                messages.append({"role": h["role"], "content": str(h["content"])[:4000]})
        messages.append({"role": "user", "content": message})

        for _ in range(6):
            resp = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=tools or None,
                tool_choice="auto" if tools else None,
                temperature=0.3,
            )
            choice = resp.choices[0].message
            if not choice.tool_calls:
                return result(choice.content or "I couldn't produce a reply. Try rephrasing?")
            tool_calls_payload = []
            for tc in choice.tool_calls:
                dumped = tc.model_dump() if hasattr(tc, "model_dump") else {}
                entry = {
                    "id": tc.id,
                    "type": "function",
                    "function": dumped.get("function")
                    or {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                # Gemini 3.x requires thought signatures to be echoed back on tool calls.
                if dumped.get("extra_content"):
                    entry["extra_content"] = dumped["extra_content"]
                tool_calls_payload.append(entry)
            messages.append(
                {
                    "role": "assistant",
                    "content": choice.content or "",
                    "tool_calls": tool_calls_payload,
                }
            )
            for tc in choice.tool_calls:
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                tool_result = _run_tool(user_id, tc.function.name, args)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(tool_result, ensure_ascii=False)[:12000],
                    }
                )
        return result("I took too many steps — try narrowing the request.")
    except Exception as e:  # noqa: BLE001
        fallback = _fallback(user_id, fb_stage, message, gh)
        return result(
            f"LLM call failed ({type(e).__name__}: {e}). Falling back to the built-in result:\n\n{fallback}"
        )
