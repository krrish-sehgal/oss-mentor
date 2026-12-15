"""Per-user markdown memory + task list + event ledger + raw notes.

File layout (all under data/users/):
  <user_id>.md             persona card (YAML-lite frontmatter + markdown sections)
  <user_id>.events.jsonl   append-only ledger of memory-relevant events
  <user_id>/notes/*.md     raw pasted notes (meeting notes, call notes, voice transcripts)

All writes go through this module under a process lock. Swapping to Postgres later means
replacing this file, not the callers.
"""

from __future__ import annotations

import json
import re
import threading
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

USERS_DIR = Path(__file__).resolve().parent.parent / "data" / "users"
_LOCK = threading.RLock()

FM_ORDER = [
    "user_id",
    "name",
    "stage",
    "github",
    "timezone",
    "time_budget_hours",
    "target_programs",
    "target_orgs",
    "languages",
    "interests",
    "target_role",
    "student_status",
    "last_github_sync",
    "last_active",
    "updated_at",
]

LIST_FIELDS = {
    "target_programs",
    "target_orgs",
    "languages",
    "interests",
}

ALLOWED_FACTS = {
    "name",
    "stage",
    "timezone",
    "time_budget_hours",
    "target_programs",
    "target_orgs",
    "languages",
    "interests",
    "target_role",
    "student_status",
    "country",
    "available_from",
    "learning_style",
}

STAGES = {"beginner", "intermediate", "final"}

SECTIONS = [
    "About",
    "Goals & constraints",
    "GitHub snapshot",
    "Current state",
    "Tasks",
    "People",
    "Mentor notes",
    "Open questions",
    "Session notes",
]

TEMPLATE = """---
user_id: {user_id}
stage: {stage}
github: {github}
updated_at: {today}
---

# About

# Goals & constraints

# GitHub snapshot

# Current state

# Tasks

# People

# Mentor notes

# Open questions

# Session notes
"""


def _safe(user_id: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "-", (user_id or "anon").strip())[:40]
    return cleaned or "anon"


def _today() -> str:
    return date.today().isoformat()


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def path(user_id: str) -> Path:
    USERS_DIR.mkdir(parents=True, exist_ok=True)
    return USERS_DIR / f"{_safe(user_id)}.md"


def events_path(user_id: str) -> Path:
    USERS_DIR.mkdir(parents=True, exist_ok=True)
    return USERS_DIR / f"{_safe(user_id)}.events.jsonl"


def notes_dir(user_id: str) -> Path:
    d = USERS_DIR / _safe(user_id) / "notes"
    d.mkdir(parents=True, exist_ok=True)
    return d


# ── Frontmatter ──────────────────────────────────────────────────
def _fmt_value(value: Any) -> str:
    if isinstance(value, (list, tuple, set)):
        items = [str(v).strip().replace(",", " ") for v in value if str(v).strip()]
        return "[" + ", ".join(items) + "]"
    return str(value).replace("\n", " ").strip()


def parse_list(value: Any) -> list[str]:
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    s = str(value or "").strip()
    if s.startswith("[") and s.endswith("]"):
        s = s[1:-1]
    return [p.strip() for p in s.split(",") if p.strip()]


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fm: dict[str, str] = {}
    for line in text[3:end].strip("\n").split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            fm[key.strip()] = value.strip()
    body = text[end + 4 :]
    if body.startswith("\n"):
        body = body[1:]
    return fm, body


def _write_frontmatter(fm: dict[str, str], body: str) -> str:
    keys = [k for k in FM_ORDER if k in fm] + [k for k in fm if k not in FM_ORDER]
    lines = []
    for key in keys:
        value = _fmt_value(fm[key])
        if value == "" and key not in {"user_id"}:
            continue
        lines.append(f"{key}: {value}")
    return "---\n" + "\n".join(lines) + "\n---\n\n" + body.lstrip("\n")


def get_frontmatter(user_id: str) -> dict[str, str]:
    with _LOCK:
        text = load(user_id)
        fm, _ = _parse_frontmatter(text)
        return fm


def get_list(user_id: str, key: str) -> list[str]:
    return parse_list(get_frontmatter(user_id).get(key, ""))


def _ensure_sections(body: str) -> str:
    lines = body.rstrip("\n").split("\n")
    existing = {line[2:].strip() for line in lines if line.startswith("# ")}
    for section in SECTIONS:
        if section not in existing:
            lines += ["", f"# {section}"]
    return "\n".join(lines).strip("\n") + "\n"


# ── Load / save ──────────────────────────────────────────────────
def load(user_id: str) -> str:
    p = path(user_id)
    return p.read_text() if p.exists() else ""


def ensure(user_id: str, stage: str = "beginner", github: str = "") -> str:
    with _LOCK:
        p = path(user_id)
        text = p.read_text() if p.exists() else ""
        if not text:
            text = TEMPLATE.format(user_id=_safe(user_id), stage=stage, github=github, today=_today())
            p.write_text(text)
            return text
        fm, body = _parse_frontmatter(text)
        if not fm:
            fm = {"user_id": _safe(user_id), "stage": stage, "github": github, "updated_at": _today()}
            body = text
        fm.setdefault("user_id", _safe(user_id))
        fm.setdefault("stage", stage)
        fm.setdefault("updated_at", _today())
        p.write_text(_write_frontmatter(fm, _ensure_sections(body)))
        return load(user_id)


def set_fields(user_id: str, **fields: Any) -> None:
    with _LOCK:
        ensure(user_id)
        p = path(user_id)
        fm, body = _parse_frontmatter(p.read_text())
        for key, value in fields.items():
            if value is None:
                continue
            if key in LIST_FIELDS:
                items = parse_list(value)
                fm[key] = _fmt_value(items)
            else:
                fm[key] = _fmt_value(value)
        fm["updated_at"] = _today()
        p.write_text(_write_frontmatter(fm, body))


def set_section(user_id: str, section: str, content: str) -> None:
    """Replace a `# Section` block body, creating the section if missing."""
    with _LOCK:
        ensure(user_id)
        p = path(user_id)
        fm, body = _parse_frontmatter(p.read_text())
        lines = body.split("\n")
        header = f"# {section}"
        try:
            start = lines.index(header)
        except ValueError:
            lines += ["", header]
            start = len(lines) - 1
        end = len(lines)
        for i in range(start + 1, len(lines)):
            if lines[i].startswith("# "):
                end = i
                break
        block = content.strip().split("\n") if content.strip() else []
        new_lines = lines[: start + 1] + ([ ""] + block if block else []) + ([""] + lines[end:] if end < len(lines) else [])
        body = "\n".join(new_lines).strip("\n") + "\n"
        p.write_text(_write_frontmatter(fm, _ensure_sections(body)))


def get_section(user_id: str, section: str) -> str:
    with _LOCK:
        text = load(user_id)
        if not text:
            return ""
        _, body = _parse_frontmatter(text)
        lines = body.split("\n")
        header = f"# {section}"
        try:
            start = lines.index(header)
        except ValueError:
            return ""
        end = len(lines)
        for i in range(start + 1, len(lines)):
            if lines[i].startswith("# "):
                end = i
                break
        return "\n".join(lines[start + 1 : end]).strip()


def _bullet_lines(section_text: str) -> list[str]:
    return [l.strip() for l in section_text.split("\n") if l.strip().startswith("- ")]


def add_bullets(
    user_id: str,
    section: str,
    bullets: list[str],
    max_items: int = 40,
) -> int:
    """Append deduplicated bullets to a section. Returns the number added."""
    with _LOCK:
        cleaned = [b.strip() for b in bullets if isinstance(b, str) and b.strip()]
        if not cleaned:
            return 0
        existing = _bullet_lines(get_section(user_id, section))
        haystack = "\n".join(existing).lower()
        added = []
        for bullet in cleaned:
            line = bullet if bullet.startswith("- ") else f"- {bullet}"
            core = re.sub(r"^-\s*(\d{4}-\d{2}-\d{2}:\s*)?", "", line).lower()
            if core and core in haystack:
                continue
            added.append(line)
            haystack += "\n" + core
        if not added:
            return 0
        combined = existing + added
        if len(combined) > max_items:
            combined = combined[-max_items:]
        set_section(user_id, section, "\n".join(combined))
        return len(added)


def append_note(user_id: str, note: str, dated: bool = True) -> None:
    text = (note or "").strip()
    if not text:
        return
    line = f"- {_today()}: {text}" if dated else f"- {text}"
    add_bullets(user_id, "Mentor notes", [line])
    append_event(user_id, "mentor_note", note=text)


# ── Tasks ────────────────────────────────────────────────────────
def _render_task(task: dict[str, Any]) -> str:
    title = str(task.get("title", "")).strip()
    if not title:
        return ""
    mark = "x" if str(task.get("status", "")).lower() in {"done", "completed", "closed"} else " "
    parts = [f"- [{mark}] {title}"]
    if task.get("due"):
        parts.append(f"due {task['due']}")
    if task.get("link"):
        parts.append(str(task["link"]))
    if task.get("id"):
        parts.append(f"id {task['id']}")
    return " · ".join(parts)


def _parse_task_line(line: str) -> dict[str, Any] | None:
    m = re.match(r"^\s*-\s*\[([ xX])\]\s*(.+)$", line)
    if not m:
        return None
    done = m.group(1).lower() == "x"
    rest = m.group(2).strip()
    task: dict[str, Any] = {"status": "done" if done else "open"}
    idm = re.search(r"\s+·\s+id\s+(\S+)\s*$", rest)
    if idm:
        task["id"] = idm.group(1)
        rest = rest[: idm.start()].rstrip()
    duem = re.search(r"\s+·\s+due\s+(\d{4}-\d{2}-\d{2})\b", rest)
    if duem:
        task["due"] = duem.group(1)
        rest = (rest[: duem.start()] + rest[duem.end() :]).strip()
    linkm = re.search(r"\s+·\s+(https?://\S+)", rest)
    if linkm:
        task["link"] = linkm.group(1)
        rest = (rest[: linkm.start()] + rest[linkm.end() :]).strip()
    task["title"] = re.sub(r"\s+·\s+", " · ", rest).strip()
    return task


def list_tasks(user_id: str, include_done: bool = True) -> list[dict[str, Any]]:
    with _LOCK:
        section = get_section(user_id, "Tasks")
        tasks = []
        for line in section.split("\n"):
            parsed = _parse_task_line(line)
            if not parsed:
                continue
            if not include_done and parsed.get("status") == "done":
                continue
            tasks.append(parsed)
        return tasks


def _save_tasks(user_id: str, tasks: list[dict[str, Any]]) -> None:
    lines = [_render_task(t) for t in tasks]
    set_section(user_id, "Tasks", "\n".join(l for l in lines if l))


def merge_tasks(user_id: str, new_tasks: list[Any]) -> dict[str, list[str]]:
    """Add/update tasks by id or case-insensitive title. Never silently reopens done tasks."""
    with _LOCK:
        existing = list_tasks(user_id)
        added: list[str] = []
        updated: list[str] = []
        for raw in new_tasks or []:
            if not isinstance(raw, dict):
                continue
            title = str(raw.get("title", "")).strip()
            if not title:
                continue
            incoming_status = str(raw.get("status", "") or "").strip().lower()
            if incoming_status in {"completed", "closed", "complete"}:
                incoming_status = "done"
            if incoming_status not in {"open", "done", "in_progress"}:
                incoming_status = ""
            norm = title.lower()
            match = None
            if raw.get("id"):
                match = next((t for t in existing if t.get("id") == raw["id"]), None)
            if match is None:
                match = next((t for t in existing if t["title"].lower() == norm), None)
            if match is None and raw.get("link"):
                match = next((t for t in existing if t.get("link") == raw["link"]), None)
            if match is not None:
                changed = False
                if incoming_status and match.get("status") != incoming_status:
                    match["status"] = incoming_status
                    changed = True
                for field in ("due", "link"):
                    value = raw.get(field)
                    if value and not match.get(field):
                        match[field] = value
                        changed = True
                if changed:
                    updated.append(match["title"])
            else:
                task = {
                    "id": str(raw.get("id") or "t" + uuid.uuid4().hex[:6]),
                    "title": title,
                    "status": incoming_status or "open",
                    "due": raw.get("due") or None,
                    "link": raw.get("link") or None,
                }
                existing.append(task)
                added.append(title)
        if added or updated:
            _save_tasks(user_id, existing)
            append_event(user_id, "tasks_updated", added=added, updated=updated)
        return {"added": added, "updated": updated}


def add_task(user_id: str, title: str, due: str | None = None, link: str | None = None) -> dict[str, list[str]]:
    return merge_tasks(user_id, [{"title": title, "due": due, "link": link}])


def set_task_status(user_id: str, task: str, status: str) -> bool:
    """Mark a task done/open by id or title substring."""
    with _LOCK:
        tasks = list_tasks(user_id)
        needle = (task or "").strip().lower()
        if not needle:
            return False
        new_status = "done" if str(status).lower() in {"done", "completed", "closed"} else "open"
        for t in tasks:
            if t.get("id") == task or needle in t["title"].lower():
                t["status"] = new_status
                _save_tasks(user_id, tasks)
                append_event(user_id, "task_status", task=t["title"], status=t["status"])
                return True
        return False


# ── People ───────────────────────────────────────────────────────
def upsert_person(user_id: str, name: str, context: str = "", status: str = "") -> bool:
    name = (name or "").strip()
    if not name:
        return False
    with _LOCK:
        lines = _bullet_lines(get_section(user_id, "People"))
        entry = f"- **{name}**"
        if context:
            entry += f" — {context.strip()}"
        if status:
            entry += f" — status: {status.strip()}"
        replaced = False
        for i, line in enumerate(lines):
            if f"**{name.lower()}**" in line.lower():
                lines[i] = entry
                replaced = True
                break
        if not replaced:
            lines.append(entry)
        set_section(user_id, "People", "\n".join(lines))
        append_event(user_id, "person", name=name, context=context, status=status)
        return True


# ── Events ───────────────────────────────────────────────────────
def append_event(user_id: str, event_type: str, **payload: Any) -> None:
    with _LOCK:
        entry = {"ts": _now_iso(), "type": event_type}
        entry.update({k: v for k, v in payload.items() if v not in (None, "", [], {})})
        with events_path(user_id).open("a") as f:
            f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")


def recent_events(user_id: str, limit: int = 20) -> list[dict[str, Any]]:
    p = events_path(user_id)
    if not p.exists():
        return []
    lines = [l for l in p.read_text().split("\n") if l.strip()]
    out = []
    for line in lines[-limit:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


# ── Raw notes ────────────────────────────────────────────────────
def save_note(user_id: str, content: str, title: str = "") -> str:
    """Store the raw note verbatim; returns a repo-relative path."""
    now = datetime.now()
    slug = re.sub(r"[^a-z0-9]+", "-", (title or "note").lower()).strip("-")[:40] or "note"
    filename = f"{now.strftime('%Y-%m-%d-%H%M%S')}-{slug}.md"
    p = notes_dir(user_id) / filename
    heading = title.strip() or "Note"
    p.write_text(
        f"---\ndate: {now.isoformat(timespec='seconds')}\ntitle: {heading}\n---\n\n# {heading}\n\n{content.strip()}\n"
    )
    append_event(user_id, "note_saved", title=heading, path=str(p.relative_to(USERS_DIR.parent.parent)))
    return str(p.relative_to(USERS_DIR.parent.parent))


def list_notes(user_id: str) -> list[str]:
    d = USERS_DIR / _safe(user_id) / "notes"
    if not d.exists():
        return []
    return sorted(str(p.relative_to(USERS_DIR.parent.parent)) for p in d.glob("*.md"))


# ── Apply an LLM-extracted memory delta ──────────────────────────
def apply_delta(
    user_id: str,
    delta: dict[str, Any],
    source: str = "chat",
    note_title: str = "",
) -> dict[str, Any]:
    """Merge an extractor JSON object into the memory file. Returns a summary of changes."""
    if not isinstance(delta, dict):
        delta = {}
    ensure(user_id)
    result: dict[str, Any] = {"facts": [], "bullets": {}, "tasks_added": [], "tasks_updated": [], "people": 0}

    # facts (whitelist only)
    raw_facts = delta.get("facts") or {}
    fact_items: list[tuple[str, Any]] = []
    if isinstance(raw_facts, dict):
        fact_items = list(raw_facts.items())
    elif isinstance(raw_facts, list):
        for item in raw_facts:
            if isinstance(item, dict) and item.get("key"):
                fact_items.append((str(item["key"]), item.get("value")))
    updates: dict[str, Any] = {}
    for key, value in fact_items:
        if key not in ALLOWED_FACTS or value in (None, "", []):
            continue
        if key == "stage" and str(value).lower() not in STAGES:
            continue
        if key == "time_budget_hours":
            try:
                value = float(value)
                if value <= 0 or value > 168:
                    continue
                value = int(value) if value == int(value) else value
            except (TypeError, ValueError):
                continue
        if key in LIST_FIELDS:
            items = parse_list(value)
            if not items:
                continue
            value = items
        updates[key] = value
        result["facts"].append(key)
    if updates:
        set_fields(user_id, **updates)
        append_event(user_id, "facts", source=source, keys=list(updates), values=updates)

    # bullet sections
    section_map = {
        "about": "About",
        "goals": "Goals & constraints",
    }
    for key, section in section_map.items():
        bullets = delta.get(key) or []
        if isinstance(bullets, str):
            bullets = [bullets]
        added = add_bullets(user_id, section, [str(b) for b in bullets if str(b).strip()])
        if added:
            result["bullets"][section] = added

    # blockers → Current state
    blockers = delta.get("blockers") or []
    if isinstance(blockers, str):
        blockers = [blockers]
    if blockers:
        added = add_bullets(user_id, "Current state", [f"Blocker: {str(b).strip()}" for b in blockers if str(b).strip()])
        if added:
            result["bullets"]["Current state"] = added

    # mentor notes (dated)
    notes = delta.get("mentor_notes") or []
    if isinstance(notes, str):
        notes = [notes]
    if notes:
        added = add_bullets(user_id, "Mentor notes", [f"- {_today()}: {str(n).strip()}" for n in notes if str(n).strip()])
        if added:
            result["bullets"]["Mentor notes"] = added

    # open questions (dated)
    questions = delta.get("questions") or []
    if isinstance(questions, str):
        questions = [questions]
    if questions:
        added = add_bullets(
            user_id,
            "Open questions",
            [f"- {_today()}: {str(q).strip()}" for q in questions if str(q).strip()],
        )
        if added:
            result["bullets"]["Open questions"] = added

    # session notes summary (paste-note flow)
    summary = delta.get("summary")
    decisions = delta.get("decisions") or []
    if isinstance(decisions, str):
        decisions = [decisions]
    session_lines = []
    if isinstance(summary, list):
        summary = " ".join(str(s) for s in summary if str(s).strip())
    if summary and str(summary).strip():
        label = note_title.strip() or "Note"
        session_lines.append(f"- {_today()} — {label}: {str(summary).strip()}")
    for d in decisions:
        if str(d).strip():
            session_lines.append(f"- {_today()} — Decision: {str(d).strip()}")
    if session_lines:
        added = add_bullets(user_id, "Session notes", session_lines, max_items=30)
        if added:
            result["bullets"]["Session notes"] = added

    # people
    people = delta.get("people") or []
    for person in people:
        if isinstance(person, str):
            person = {"name": person}
        if not isinstance(person, dict):
            continue
        if upsert_person(
            user_id,
            str(person.get("name", "")),
            str(person.get("context", "") or ""),
            str(person.get("status", "") or ""),
        ):
            result["people"] += 1

    # tasks
    tasks = delta.get("tasks") or []
    if isinstance(tasks, dict):
        tasks = [tasks]
    if tasks:
        merged = merge_tasks(user_id, tasks)
        result["tasks_added"] = merged["added"]
        result["tasks_updated"] = merged["updated"]

    append_event(user_id, "memory_delta", source=source, facts=result["facts"], tasks_added=result["tasks_added"])
    return result
