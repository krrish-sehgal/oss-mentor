"""Cheap-model memory extraction: chat turns + pasted notes -> structured JSON deltas."""

from __future__ import annotations

import json
import os
from datetime import date

CHAT_SYSTEM = """You are the memory extractor for an open-source mentoring agent. Given the student's existing
memory file and the latest exchange, extract ONLY NEW, durable information that would help an agent
recommend the student's next steps. Never duplicate what is already in memory. Never invent facts.

Return ONLY valid JSON (no markdown fences) with this exact shape:
{
  "facts": {"key": "value"},
  "about": ["short durable bullet about who the student is"],
  "goals": ["goal, deadline, constraint, or preference"],
  "tasks": [{"title": "imperative task", "status": "open|done", "due": "YYYY-MM-DD or null", "link": "url or null"}],
  "people": [{"name": "person or maintainer name", "context": "who they are", "status": ""}],
  "blockers": ["what is currently blocking the student"],
  "questions": ["open question worth following up on"],
  "mentor_notes": ["durable observation about how to mentor this student"]
}

Rules:
- Allowed fact keys only: name, stage, timezone, time_budget_hours, target_programs, target_orgs,
  languages, interests, target_role, student_status, country, available_from, learning_style.
  stage must be beginner, intermediate, or final. target_programs/target_orgs/languages/interests are arrays.
- Tasks: only add when the student commits to or accepts a concrete next action. Mark status "done" only if
  the student explicitly says it is done. Use due only when the student clearly states a date; otherwise null.
- Keep every bullet short (under 20 words). Use the existing memory to avoid repeats and contradictions.
- Return empty objects/arrays for everything with nothing new. Today's date: __TODAY__.
"""

NOTE_SYSTEM = """You are the memory extractor for an open-source mentoring agent. The student pasted raw notes
(meeting notes, call notes, study log, or a voice-memo transcript). Extract what should be remembered and
what the student committed to doing next. Be faithful to the notes; never invent facts, names, or dates.

Return ONLY valid JSON (no markdown fences) with this exact shape:
{
  "summary": "2-3 sentence summary of the notes",
  "decisions": ["decision made in the notes"],
  "facts": {"key": "value"},
  "about": ["durable bullet about the student"],
  "goals": ["goal, deadline, or constraint"],
  "tasks": [{"title": "concrete next action", "status": "open|done", "due": "YYYY-MM-DD or null", "link": "url or null"}],
  "people": [{"name": "person", "context": "who they are", "status": "e.g. replied / to contact"}],
  "blockers": ["blocker"],
  "questions": ["open question"],
  "mentor_notes": ["observation about how to mentor them"]
}

Rules:
- Allowed fact keys only: name, stage, timezone, time_budget_hours, target_programs, target_orgs,
  languages, interests, target_role, student_status, country, available_from, learning_style.
- Each checkbox item or "next step / TODO / follow up" in the notes becomes a task. Include due dates only
  when stated. Use existing memory to avoid duplicating tasks that are already tracked.
- Use the note date (if present) to resolve relative dates like "tomorrow" or "next Friday".
- Return empty values where nothing applies. Today's date: __TODAY__. Note title: {title}.
"""


def _client():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        return None, None
    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=key,
            base_url=os.getenv(
                "GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
            ),
        )
        return client, os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    except Exception:  # noqa: BLE001
        return None, None


def _parse_json_object(text: str) -> dict:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    start = raw.find("{")
    if start == -1:
        return {}
    try:
        obj, _ = json.JSONDecoder().raw_decode(raw[start:])
        return obj if isinstance(obj, dict) else {}
    except json.JSONDecodeError:
        end = raw.rfind("}")
        if end > start:
            try:
                obj = json.loads(raw[start : end + 1])
                return obj if isinstance(obj, dict) else {}
            except json.JSONDecodeError:
                return {}
    return {}


def _complete_json(system: str, user: str) -> dict:
    client, model = _client()
    if client is None:
        return {}
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
        )
        return _parse_json_object(resp.choices[0].message.content or "")
    except Exception:  # noqa: BLE001
        return {}


def extract_chat_delta(existing_memory: str, user_message: str, assistant_reply: str) -> dict:
    system = CHAT_SYSTEM.replace("__TODAY__", date.today().isoformat())
    user = (
        "<existing_memory>\n"
        + (existing_memory or "(empty)")[:5000]
        + "\n</existing_memory>\n\n<latest_exchange>\nStudent:\n"
        + (user_message or "")[:2000]
        + "\n\nAssistant:\n"
        + (assistant_reply or "")[:2500]
        + "\n</latest_exchange>\n\nExtract only new durable memory as JSON."
    )
    return _complete_json(system, user)


def extract_note_delta(existing_memory: str, note_text: str, title: str = "") -> dict:
    system = (
        NOTE_SYSTEM.replace("__TODAY__", date.today().isoformat()).replace(
            "__TITLE__", title or "(untitled)"
        )
    )
    user = (
        "<existing_memory>\n"
        + (existing_memory or "(empty)")[:5000]
        + "\n</existing_memory>\n\n<pasted_notes>\n"
        + (note_text or "")[:6000]
        + "\n</pasted_notes>\n\nExtract memory and action items as JSON."
    )
    return _complete_json(system, user)
