# oss-mentor (v0)

A tiny chat-based open-source mentor for students. One page, three jobs depending on the
student's stage:

| Stage | What it does | Data |
|---|---|---|
| **beginner** | Ranks 30 curated GSoC orgs by skill fit + live GitHub activity, returns starter issues | `data/orgs.json` |
| **intermediate** | Finds recent GSoC contributors (alumni) to reach out to + drafts an outreach message | `data/alumni.json` (GSoC archive 2024–2026) |
| **final** | Tailored GSoC proposal outline, this-month plan, checklist, org context | `knowledge/proposal_guide.md` + org data |

Every user gets one markdown memory file in `data/users/<id>.md` (profile + GitHub snapshot +
mentor notes). No database, no auth. If `GEMINI_API_KEY` is unset, a deterministic
rule-based fallback still answers all three modes.

## Run

```bash
uv sync
cp .env.example .env   # add GEMINI_API_KEY for the full agent (optional)
uv run uvicorn app.main:app --reload --port 8000
# open http://localhost:8000
```

## Refresh data

```bash
cd scripts
python3 build_gsoc_data.py        # rebuild data/orgs.json + data/alumni.json from the GSoC archive API
python3 fetch_org_activity.py     # enrich orgs with GitHub activity + open "good first issue"s (uses `gh`)
```

Edit `scripts/curated_orgs.py` to change the 30 orgs. `fetch_org_activity.py` spends ~2.5 min
because of GitHub search rate limits.


## Memory

Every user has a persistent memory under `data/users/`:

```
<id>.md             persona card: frontmatter facts + sections
  sections: About, Goals & constraints, GitHub snapshot, Current state, Tasks,
            People, Mentor notes, Open questions, Session notes
<id>.events.jsonl   append-only ledger (github sync, notes, facts, tasks, deltas)
<id>/notes/*.md     raw pasted meeting notes / call notes (verbatim)
```

How it is filled:
- **GitHub sync** (on chat when a GitHub username is set): languages, active repos, merged PR count,
  recent PRs with state (merged/open/closed) -> `GitHub snapshot` + frontmatter fields.
- **Pasted notes** (UI: *Paste notes*, `POST /api/notes`): raw note saved verbatim, then a cheap-model
  extractor updates facts, About/Goals, People, blockers (`Current state`), Open questions, Session notes
  summary, and adds tasks.
- **Chat turns** (background after each non-trivial reply): extractor pulls only new durable facts,
  tasks, blockers, people and mentor notes. Tasks reported done get checked off automatically.
- **Agent tools**: `add_task`, `complete_task`, `remember` let the agents maintain memory directly.

`GET /api/memory/{user_id}` returns the markdown + parsed task list. Every prompt gets the whole
persona card under `<user_memory>`, so recommendations are grounded in goals, open tasks and recent
GitHub activity.

## Layout

```
app/main.py       FastAPI: / (page) and POST /api/chat
app/agent.py      system prompt, LLM tool loop, no-key fallback
app/tools.py      recommend_orgs, find_alumni, proposal_context, github_user_summary
app/memory.py     markdown memory, tasks, events ledger, raw notes
app/extract.py    cheap-model extractors for chat turns and pasted notes
app/data.py       JSON loaders
scripts/          GSoC data builder + GitHub activity fetcher
knowledge/        proposal guide / rubric
static/           single-page chat UI
data/             generated org/alumni JSON + per-user markdown memory
```

Future: replace markdown memory with Postgres/pgvector, newer LLM tool loop, Telegram daily
check-ins — all behind `memory.py` and `tools.py`.
