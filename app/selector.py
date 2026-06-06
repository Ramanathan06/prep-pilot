"""Adaptive selection — pick what you're weakest at, with a nudge toward unseen
topics and a little spaced repetition. This is what makes it a coach, not a bank.
"""

from __future__ import annotations

import random

from .schemas import Attempt, Mastery, Question
from .store import Bank, MasteryMap


def _weight(q: Question, mastery: MasteryMap, day: int) -> float:
    m = mastery.get((q.section, q.topic))
    if m is None or m.attempts == 0:
        return 1.0  # unseen topic — high priority
    recency = 0.2 if m.last_seen_day == day else 0.0
    return (1.0 - m.score) + 0.1 + recency  # weaker mastery -> more likely


def pick_questions(
    bank: Bank,
    mastery: MasteryMap,
    n: int,
    day: int,
    sections: list[str] | None = None,
) -> list[Question]:
    pool = [q for q in bank.questions if not sections or q.section in sections]
    chosen: list[Question] = []
    for _ in range(min(n, len(pool))):
        weights = [_weight(q, mastery, day) for q in pool]
        idx = random.choices(range(len(pool)), weights=weights, k=1)[0]
        chosen.append(pool.pop(idx))  # without replacement
    return chosen


def update_mastery(mastery: MasteryMap, attempt: Attempt, day: int) -> None:
    key = (attempt.section, attempt.topic)
    m = mastery.get(key) or Mastery(section=attempt.section, topic=attempt.topic)
    target = 1.0 if attempt.correct else 0.0
    alpha = 0.4  # exponential moving average toward correct/incorrect
    m.score = (1 - alpha) * m.score + alpha * target
    m.attempts += 1
    m.last_seen_day = day
    mastery[key] = m
