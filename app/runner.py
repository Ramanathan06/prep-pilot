"""Shared mock-running helpers used by both the CLI and the diagnostic.

Kept here (not duplicated in each script) so question display, grading, and the
review line have exactly one implementation. `grade` is pure — easy to unit-test.
"""

from __future__ import annotations

import time

from .schemas import Attempt, Question


def grade(q: Question, raw: str) -> tuple[str, bool]:
    """Normalize a raw answer and decide correctness.

    For MCQs the user types a 1-based option number; we store the 0-based index
    and compare to q.answer. For free-answer questions we compare text, case- and
    space-insensitively.
    """
    raw = raw.strip()
    if q.options:
        chosen = str(int(raw) - 1) if raw.isdigit() else raw
        return chosen, chosen == q.answer
    return raw, raw.lower() == q.answer.strip().lower()


def ask(q: Question, index: int) -> Attempt:
    """Print one question, time the answer, and return the graded Attempt."""
    print(f"Q{index}  [{q.section}/{q.topic}]   (target {q.time_budget_sec}s)")
    print(q.stem)
    for j, opt in enumerate(q.options):
        print(f"  {j + 1}. {opt}")
    t0 = time.time()
    raw = input("Your answer: ")
    secs = time.time() - t0
    chosen, correct = grade(q, raw)
    print()
    return Attempt(
        question_id=q.id,
        section=q.section,
        topic=q.topic,
        chosen=chosen,
        correct=correct,
        seconds=secs,
    )


def review_line(q: Question, a: Attempt) -> str:
    """One-line post-mortem for a question, with the fast shortcut."""
    mark = "OK " if a.correct else "X  "
    ans_txt = q.options[int(q.answer)] if q.options else q.answer
    line = f"{mark}[{q.topic}] answer: {ans_txt}   ({a.seconds:.0f}s)"
    if q.shortcut:
        line += f"\n     shortcut: {q.shortcut}"
    return line
