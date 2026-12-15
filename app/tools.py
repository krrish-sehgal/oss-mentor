"""Deterministic tools: org matching, GSoC alumni lookup, proposal context, GitHub lookup."""

from __future__ import annotations

import math
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import httpx

from .data import alumni, orgs

GUIDE_PATH = Path(__file__).resolve().parent.parent / "knowledge" / "proposal_guide.md"

ALIASES = {
    "ts": "typescript",
    "js": "javascript",
    "jsx": "javascript",
    "node": "javascript",
    "nodejs": "javascript",
    "node.js": "javascript",
    "cpp": "c++",
    "cplusplus": "c++",
    "py": "python",
    "golang": "go",
    "k8s": "kubernetes",
    "ml": "machine learning",
    "ai": "machine learning",
    "dl": "deep learning",
}

BUCKET_TOKENS = {
    "python-ai": ["python", "machine learning", "django", "ai"],
    "web-ts": ["javascript", "typescript", "react", "node"],
    "go-cloud": ["go", "kubernetes", "cloud", "docker", "devops"],
    "systems": ["c", "c++", "rust", "linux", "systems"],
}

STOP = {
    "i", "a", "an", "the", "and", "or", "to", "of", "in", "on", "for", "with", "is", "am",
    "want", "like", "love", "interested", "interest", "work", "working", "know", "learning",
    "beginner", "intermediate", "final", "stage", "student", "help", "please", "some", "any",
    "my", "me", "you", "have", "has", "done", "using", "use", "good", "at", "new",
}


def _tokens(text: str) -> list[str]:
    raw = [t.lower() for t in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]*", text or "")]
    out = []
    for t in raw:
        t = ALIASES.get(t, t).strip(".-")
        if len(t) >= 2 and t not in STOP:
            out.append(t)
    return out


def _org_corpus(org: dict) -> set[str]:
    stats = org.get("github_stats") or {}
    parts = [
        org.get("name", ""),
        org.get("tagline", ""),
        " ".join(org.get("tech_tags", [])),
        " ".join(org.get("topic_tags", [])),
        " ".join(stats.get("languages", [])),
        " ".join(BUCKET_TOKENS.get(org.get("bucket", ""), [])),
        " ".join(BUCKET_TOKENS.get(org.get("bucket", ""), [])),
    ]
    return set(_tokens(" ".join(parts)))


def _match_org(query: str) -> dict | None:
    q = (query or "").strip().lower()
    if not q:
        return None
    best = None
    best_score = 0
    for o in orgs():
        hay = " ".join(
            [o.get("name", ""), o.get("github", ""), o.get("gsoc_slug", ""), o.get("tagline", "")]
        ).lower()
        score = 0
        if q == o.get("github", "").lower() or q == o.get("name", "").lower() or q == o.get("gsoc_slug", ""):
            score = 100
        elif q in hay:
            score = 50 + len(q)
        else:
            qt = set(_tokens(q))
            hayt = set(_tokens(hay))
            overlap = len(qt & hayt)
            if overlap:
                score = overlap * 5
        if score > best_score:
            best, best_score = o, score
    return best if best_score > 0 else None


def _activity_components(org: dict, now: datetime) -> dict:
    stats = org.get("github_stats") or {}
    gfi = stats.get("good_first_issues_open", 0) or 0
    merged = stats.get("merged_prs_90d", 0) or 0
    active30 = stats.get("active_repos_30d", 0) or 0
    last_push = stats.get("last_push")
    recency = 0.0
    if last_push:
        try:
            dt = datetime.fromisoformat(last_push)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            days = max(0.0, (now - dt).total_seconds() / 86400)
            recency = max(0.0, 1.0 - days / 90.0)
        except ValueError:
            pass
    return {
        "gfi": min(1.0, math.log1p(gfi) / math.log1p(100)),
        "merged": min(1.0, math.log1p(merged) / math.log1p(300)),
        "active": min(1.0, active30 / 8.0),
        "recency": recency,
        "raw_gfi": gfi,
        "raw_merged": merged,
        "raw_active30": active30,
        "recent_projects": org.get("projects_latest_year") or 0,
    }


def recommend_orgs(
    skills: list[str] | None = None,
    interests: str = "",
    stage: str = "beginner",
    limit: int = 5,
) -> list[dict]:
    now = datetime.now(timezone.utc)
    skill_tokens = set(_tokens(" ".join(skills or []) + " " + (interests or "")))
    stage = (stage or "beginner").lower()
    results = []
    for org in orgs():
        if not org.get("github_stats"):
            continue
        corpus = _org_corpus(org)
        if skill_tokens:
            hits = sorted(t for t in skill_tokens if t in corpus)
            skill_fit = len(hits) / len(skill_tokens)
            matched_skills = hits
        else:
            skill_fit = 0.4
            matched_skills = []
        a = _activity_components(org, now)
        activity = 0.3 * a["gfi"] + 0.3 * a["merged"] + 0.25 * a["active"] + 0.15 * a["recency"]
        program = 1.0 if (org.get("projects_latest_year") or 0) >= 2025 else 0.5
        if stage.startswith("begin"):
            act = 0.45 * a["gfi"] + 0.2 * a["merged"] + 0.2 * a["active"] + 0.15 * a["recency"]
            score = 0.45 * skill_fit + 0.45 * act + 0.10 * program
        elif stage.startswith("inter"):
            act = 0.25 * a["gfi"] + 0.35 * a["merged"] + 0.25 * a["active"] + 0.15 * a["recency"]
            score = 0.45 * skill_fit + 0.45 * act + 0.10 * program
        else:
            score = 0.40 * skill_fit + 0.35 * activity + 0.25 * program

        stats = org.get("github_stats") or {}
        why_bits = []
        if matched_skills:
            why_bits.append("matches " + ", ".join(matched_skills[:4]))
        why_bits.append(f"{a['raw_gfi']} open good-first issues")
        why_bits.append(f"{a['raw_merged']} PRs merged in 90d")
        why_bits.append(f"{a['raw_active30']} repos active in 30d")
        if org.get("projects_latest_year"):
            why_bits.append(f"GSoC org through {org['projects_latest_year']}")
        starter = (stats.get("starter_issues") or [])[:3]
        results.append(
            {
                "name": org["name"],
                "github": org["github"],
                "bucket": org["bucket"],
                "score": round(score, 3),
                "skill_fit": round(skill_fit, 2),
                "why": "; ".join(why_bits),
                "languages": stats.get("languages", []),
                "tech_tags": org.get("tech_tags", [])[:8],
                "activity": {
                    "good_first_issues_open": a["raw_gfi"],
                    "merged_prs_90d": a["raw_merged"],
                    "active_repos_30d": a["raw_active30"],
                    "last_push": stats.get("last_push"),
                },
                "gsoc_years": org.get("gsoc_years", []),
                "recent_gsoc_projects": org.get("recent_projects", [])[:3],
                "starter_issues": starter,
            }
        )
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[: max(1, min(limit, 10))]


def find_alumni(
    org: str = "",
    technology: str = "",
    year: int | None = None,
    limit: int = 5,
) -> list[dict]:
    target = _match_org(org)
    tech_tokens = set(_tokens(technology))
    scored = []
    for a in alumni():
        if target and a["gsoc_slug"] != target["gsoc_slug"]:
            continue
        if year and a["year"] != year:
            continue
        hay = " ".join(
            [a.get("project", ""), " ".join(a.get("tech_tags", [])), " ".join(a.get("topic_tags", [])), a.get("summary", "")]
        )
        hay_tokens = set(_tokens(hay))
        overlap = len(tech_tokens & hay_tokens) if tech_tokens else 0
        if tech_tokens and overlap == 0:
            continue
        scored.append((overlap, a["year"], a))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    out = []
    for _, _, a in scored[: max(1, min(limit, 15))]:
        out.append(
            {
                "name": a["name"],
                "year": a["year"],
                "org": a["org"],
                "github_org": a["github_org"],
                "project": a["project"],
                "tech_tags": a["tech_tags"][:4],
                "project_url": a.get("project_url", ""),
                "linkedin_search": a.get("linkedin_search", ""),
                "github_search": a.get("github_search", ""),
            }
        )
    return out


def proposal_context(org: str = "", idea: str = "") -> dict:
    guide = GUIDE_PATH.read_text()
    target = _match_org(org)
    org_info = None
    if target:
        examples = find_alumni(org=target["github"], limit=5)
        org_info = {
            "name": target["name"],
            "github": target["github"],
            "tech_tags": target.get("tech_tags", [])[:10],
            "topic_tags": target.get("topic_tags", [])[:10],
            "recent_gsoc_projects": target.get("recent_projects", [])[:6],
            "recent_alumni_examples": [
                {"name": e["name"], "year": e["year"], "project": e["project"]} for e in examples[:3]
            ],
        }
    return {"guide": guide, "org": org_info, "idea": idea}


def github_user_summary(username: str) -> dict:
    username = (username or "").strip().lstrip("@")
    if not username:
        return {"error": "no username"}
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "oss-mentor/0.1"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with httpx.Client(timeout=15, headers=headers) as client:
            u = client.get(f"https://api.github.com/users/{username}")
            if u.status_code != 200:
                return {"error": f"GitHub user not found ({u.status_code})"}
            user = u.json()
            repos = client.get(
                f"https://api.github.com/users/{username}/repos",
                params={"per_page": 100, "sort": "pushed", "type": "owner"},
            ).json()
            if not isinstance(repos, list):
                repos = []
            lang_counts: dict[str, int] = {}
            active_recent = 0
            for r in repos:
                if r.get("fork"):
                    continue
                if r.get("language"):
                    lang_counts[r["language"]] = lang_counts.get(r["language"], 0) + 1
                pushed = r.get("pushed_at")
                if pushed:
                    try:
                        dt = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
                        if (datetime.now(timezone.utc) - dt).days <= 30:
                            active_recent += 1
                    except ValueError:
                        pass
            languages = [k for k, _ in sorted(lang_counts.items(), key=lambda kv: -kv[1])[:5]]
            merged_external = None
            recent_prs = []
            try:
                s = client.get(
                    "https://api.github.com/search/issues",
                    params={"q": f"author:{username} is:pr is:merged", "per_page": 1},
                )
                if s.status_code == 200:
                    merged_external = s.json().get("total_count")
                prs = client.get(
                    "https://api.github.com/search/issues",
                    params={
                        "q": f"author:{username} is:pr",
                        "sort": "updated",
                        "order": "desc",
                        "per_page": 8,
                    },
                )
                if prs.status_code == 200:
                    for it in prs.json().get("items") or []:
                        repo = "/".join((it.get("repository_url") or "").split("/")[-2:])
                        pr_meta = it.get("pull_request") or {}
                        pr_state = "merged" if pr_meta.get("merged_at") else (it.get("state") or "open")
                        recent_prs.append(
                            {
                                "title": it.get("title", ""),
                                "repo": repo,
                                "state": pr_state,
                                "url": it.get("html_url", ""),
                                "updated_at": it.get("updated_at", ""),
                            }
                        )
            except httpx.HTTPError:
                pass
            return {
                "username": username,
                "name": user.get("name") or username,
                "bio": user.get("bio") or "",
                "public_repos": user.get("public_repos", 0),
                "followers": user.get("followers", 0),
                "languages": languages,
                "active_repos_30d": active_recent,
                "merged_prs_total": merged_external,
                "recent_prs": recent_prs,
                "profile_url": user.get("html_url", ""),
            }
    except httpx.HTTPError as e:
        return {"error": f"github lookup failed: {e}"}
