"""Pydantic models — the single source of truth for every shape in the system.

These same models are handed to Claude via `client.messages.parse(output_format=...)`,
so the API returns already-validated objects. No hand-parsing anywhere.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Section = Literal["quant", "logical", "verbal", "coding", "cs"]
Difficulty = Literal["easy", "medium", "hard"]


class Question(BaseModel):
    """A stored, ready-to-serve question."""

    id: str
    section: Section
    topic: str
    difficulty: Difficulty = "medium"
    stem: str
    options: list[str] = Field(default_factory=list)  # 4 choices; empty => free answer
    answer: str  # MCQ: 0-based index as a string ("0".."3"); free: the value
    shortcut: str = ""  # the fastest method — what wins a speed test
    explanation: str = ""
    time_budget_sec: int = 60
    verified: bool = False  # never serve a generated question with this False


class Attempt(BaseModel):
    question_id: str
    section: Section
    topic: str
    chosen: str
    correct: bool
    seconds: float


class Mastery(BaseModel):
    """Running estimate of how well you know one (section, topic). Drives the selector."""

    section: Section
    topic: str
    score: float = 0.0  # 0..1
    attempts: int = 0
    last_seen_day: int = 0  # for spaced repetition


class CoachPlan(BaseModel):
    """Structured diagnosis the Coach returns after a mock."""

    weak_topics: list[str]
    likely_cause: str  # "concept gap" | "too slow" | "careless" | ...
    tomorrow: list[str]
    morale_line: str


class GeneratedQuestion(BaseModel):
    """What the generator proposes (no id/verified yet — assigned after verification)."""

    section: Section
    topic: str
    difficulty: Difficulty
    stem: str
    options: list[str]
    answer: str
    shortcut: str
    explanation: str
    time_budget_sec: int = 60


class Verdict(BaseModel):
    """The verifier's independent judgement of a generated question. The moat."""

    independent_answer: str  # 0-based index the verifier reached on its own
    agrees: bool
    reason: str
