#!/usr/bin/env python3
"""Day-1 diagnostic — one timed question per section, then a weak-spot readout
that tells you where Days 2-8 should focus.

Runs fully offline (no API key). It pulls one question from each of the five
sections (adaptively — weak topics get probed more on repeat runs), times you,
then prints, per section, whether you were solid / slow / weak.

    cd ~/prep-pilot
    python scripts/diagnostic.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.runner import ask, review_line  # noqa: E402
from app.schemas import Attempt, Question  # noqa: E402
from app.selector import pick_questions, update_mastery  # noqa: E402
from app.store import Bank, append_attempts, load_mastery, save_mastery  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

SECTIONS = [
    ("quant", "Quantitative Aptitude"),
    ("logical", "Logical Reasoning"),
    ("verbal", "Verbal & English"),
    ("coding", "Coding / DSA"),
    ("cs", "CS Fundamentals"),
]


def main(day: int = 1) -> None:
    bank = Bank(DATA / "seed_questions.json")
    mastery = load_mastery(DATA / "mastery.json")

    print("\n=== PrepPilot — Day 1 Diagnostic ===")
    print("One question per section, timed. No Googling — be honest, this finds weak spots.\n")

    attempts: list[Attempt] = []
    asked: dict[str, tuple[Question, Attempt]] = {}
    start = time.time()
    for i, (sec, label) in enumerate(SECTIONS, 1):
        picks = pick_questions(bank, mastery, 1, day, sections=[sec])
        if not picks:
            print(f"({label}: no questions in the bank yet)\n")
            continue
        q = picks[0]
        a = ask(q, i)
        attempts.append(a)
        asked[sec] = (q, a)
        update_mastery(mastery, a, day)
    elapsed = time.time() - start

    # ---- weak-spot readout ----
    n_correct = sum(a.correct for a in attempts)
    print("=" * 60)
    print(f"Diagnostic: {n_correct}/{len(attempts)} correct    Total time: {elapsed:.0f}s")
    print("=" * 60)

    weak: list[str] = []
    slow: list[str] = []
    for sec, label in SECTIONS:
        if sec not in asked:
            continue
        q, a = asked[sec]
        if not a.correct:
            tag = "WEAK  (got it wrong)"
            weak.append(label)
        elif a.seconds > q.time_budget_sec:
            tag = f"SLOW  ({a.seconds:.0f}s vs {q.time_budget_sec}s target)"
            slow.append(label)
        else:
            tag = "solid"
        print(f"  {label:24} {tag}")

    print("\n--- where to focus Days 2-8 ---")
    rank = 1
    if weak:
        print(f"{rank}) Fix first (wrong today): " + ", ".join(weak))
        rank += 1
    if slow:
        print(f"{rank}) Speed up (right but slow): " + ", ".join(slow))
    if not weak and not slow:
        print("Strong across the board. Raise difficulty and start full-length timed mocks.")

    print("\n--- answers & shortcuts ---")
    for sec, _ in SECTIONS:
        if sec in asked:
            q, a = asked[sec]
            print(review_line(q, a))

    save_mastery(DATA / "mastery.json", mastery)
    append_attempts(DATA / "attempts.json", attempts)
    print("\nSaved. For an AI-written plan from this run:  python -m app.coach")


if __name__ == "__main__":
    main()
