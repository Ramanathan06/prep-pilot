"""Local persistence — the question bank plus your progress (mastery + attempts).

Deliberately just JSON files for v1 so the whole thing runs with zero setup. The
swap to SQLite / pgvector (for semantic dedup of generated questions) is a v2 change
behind this same interface — exactly how InboxZero swaps its vector store.
"""

from __future__ import annotations

import json
from pathlib import Path

from .schemas import Attempt, Mastery, Question

MasteryMap = dict[tuple[str, str], Mastery]


class Bank:
    """The question bank, loaded from data/seed_questions.json."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text())
        self.questions: list[Question] = [Question(**q) for q in raw]

    def by_section(self, section: str) -> list[Question]:
        return [q for q in self.questions if q.section == section]


def load_mastery(path: Path) -> MasteryMap:
    if not path.exists():
        return {}
    out: MasteryMap = {}
    for row in json.loads(path.read_text()):
        m = Mastery(**row)
        out[(m.section, m.topic)] = m
    return out


def save_mastery(path: Path, mastery: MasteryMap) -> None:
    path.write_text(json.dumps([m.model_dump() for m in mastery.values()], indent=2))


def append_attempts(path: Path, attempts: list[Attempt]) -> None:
    existing = json.loads(path.read_text()) if path.exists() else []
    existing.extend(a.model_dump() for a in attempts)
    path.write_text(json.dumps(existing, indent=2))
