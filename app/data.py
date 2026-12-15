"""JSON data accessors for orgs and GSoC alumni."""

import json
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def orgs() -> list[dict]:
    return json.loads((DATA / "orgs.json").read_text())


@lru_cache(maxsize=1)
def alumni() -> list[dict]:
    return json.loads((DATA / "alumni.json").read_text())
