import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import agent, extract, memory

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
STANZA_ENV = ROOT.parent / "stanza" / ".env.local"
if not os.getenv("GEMINI_API_KEY") and STANZA_ENV.exists():
    load_dotenv(STANZA_ENV)

app = FastAPI(title="oss-mentor")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class NoteIn(BaseModel):
    user_id: str = "anon"
    title: str = ""
    content: str
    github: str = ""


class ChatIn(BaseModel):
    user_id: str = "anon"
    agent: str | None = None
    stage: str | None = None
    github: str = ""
    message: str
    history: list[dict] = Field(default_factory=list)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(ROOT / "static" / "index.html")


@app.post("/api/chat")
def chat(body: ChatIn) -> dict:
    return agent.run_turn(
        user_id=body.user_id,
        message=body.message,
        history=body.history,
        github=body.github,
        agent=body.agent or "",
        stage=body.stage,
    )


@app.post("/api/notes")
def add_note(body: NoteIn) -> dict:
    content = (body.content or "").strip()
    if not content:
        raise HTTPException(status_code=400, detail="Paste some notes first.")
    user_id = (body.user_id or "").strip() or "anon"
    title = (body.title or "").strip()
    memory.ensure(user_id)
    if (body.github or "").strip():
        memory.set_fields(user_id, github=body.github.strip())
    note_path = memory.save_note(user_id, content, title)
    delta = extract.extract_note_delta(memory.load(user_id), content, title)
    if not delta or not any(
        delta.get(k)
        for k in (
            "summary", "decisions", "facts", "about", "goals", "tasks",
            "people", "blockers", "questions", "mentor_notes",
        )
    ):
        label = title or "Note"
        memory.add_bullets(
            user_id, "Session notes", [f"- {date.today().isoformat()} — {label}: saved ({len(content)} chars)"]
        )
    applied = memory.apply_delta(user_id, delta or {}, source="note", note_title=title)
    memory.append_event(
        user_id,
        "note_ingested",
        title=title or "Note",
        path=note_path,
        summary=(delta or {}).get("summary", ""),
    )
    return {
        "ok": True,
        "note_path": note_path,
        "summary": (delta or {}).get("summary") or "",
        "applied": applied,
    }


@app.get("/api/memory/{user_id}")
def get_memory(user_id: str) -> dict:
    return {
        "markdown": memory.load(user_id),
        "tasks": memory.list_tasks(user_id),
    }
