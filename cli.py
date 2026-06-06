#!/usr/bin/env python3
"""PrepPilot CLI — a timed mock runner over the local seed bank.

Runs fully offline, no API key needed. It picks questions adaptively (weak topics
first), times each answer, scores you, shows the fast shortcut for every question,
and saves your progress so the Coach (python -m app.coach) can plan tomorrow.

    cd ~/prep-pilot
    python cli.py                 # 5 questions, mixed
    python cli.py -n 10           # 10 questions
    python cli.py -s quant cs     # only quant + CS
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from app.schemas import Attempt
from app.selector import pick_questions, update_mastery
from app.store import Bank, append_attempts, load_mastery, save_mastery

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def run_mock(n: int, sections: list[str] | None, day: int) -> None:
    bank = Bank(DATA / "seed_questions.json")
    mastery = load_mastery(DATA / "mastery.json")
    questions = pick_questions(bank, mastery, n, day, sections)

    print(f"\n=== PrepPilot mock — {len(questions)} questions ===")
    print("For MCQs, type the option number (1-4). Time yourself — speed matters.\n")

    attempts: list[Attempt] = []
    start_all = time.time()
    for i, q in enumerate(questions, 1):
        print(f"Q{i}  [{q.section}/{q.topic}]   (target {q.time_budget_sec}s)")
        print(q.stem)
        for j, opt in enumerate(q.options):
            print(f"  {j + 1}. {opt}")
        t0 = time.time()
        ans = input("Your answer: ").strip()
        secs = time.time() - t0

        if q.options:  # MCQ: accept 1-based number, compare to 0-based answer index
            chosen = str(int(ans) - 1) if ans.isdigit() else ans
            correct = chosen == q.answer
        else:  # free answer
            chosen = ans
            correct = ans.strip().lower() == q.answer.strip().lower()

        a = Attempt(
            question_id=q.id,
            section=q.section,
            topic=q.topic,
            chosen=chosen,
            correct=correct,
            seconds=secs,
        )
        attempts.append(a)
        update_mastery(mastery, a, day)
        print()

    elapsed = time.time() - start_all
    n_correct = sum(a.correct for a in attempts)
    print("=" * 56)
    print(f"Score: {n_correct}/{len(attempts)}    Total time: {elapsed:.0f}s")
    print("=" * 56)
    for a, q in zip(attempts, questions):
        mark = "OK " if a.correct else "X  "
        ans_txt = q.options[int(q.answer)] if q.options else q.answer
        print(f"{mark}[{q.topic}] answer: {ans_txt}   ({a.seconds:.0f}s)")
        if q.shortcut:
            print(f"     shortcut: {q.shortcut}")

    save_mastery(DATA / "mastery.json", mastery)
    append_attempts(DATA / "attempts.json", attempts)
    print("\nProgress saved. Diagnose with:  python -m app.coach")


def main() -> None:
    ap = argparse.ArgumentParser(description="PrepPilot timed mock runner")
    ap.add_argument("-n", "--num", type=int, default=5, help="number of questions")
    ap.add_argument(
        "-s",
        "--sections",
        nargs="*",
        default=None,
        help="limit to sections: quant logical verbal coding cs",
    )
    ap.add_argument("-d", "--day", type=int, default=1, help="day index for spaced repetition")
    args = ap.parse_args()
    run_mock(args.num, args.sections, args.day)


if __name__ == "__main__":
    main()
