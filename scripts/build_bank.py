#!/usr/bin/env python3
"""Grow the verified question bank: generate -> independently verify -> keep only
the questions the verifier confirms. The generate->verify->store pipeline.

    export ANTHROPIC_API_KEY=sk-ant-...
    python scripts/build_bank.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings  # noqa: E402
from app.generate import generate_question  # noqa: E402
from app.schemas import Question  # noqa: E402
from app.verify import verify_question  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# (section, topic, difficulty) targets to generate. Add your weak topics here.
TARGETS = [
    ("quant", "time_and_work", "medium"),
    ("quant", "percentages", "easy"),
    ("logical", "number_series", "medium"),
    ("verbal", "error_spotting", "medium"),
    ("cs", "time_complexity", "easy"),
]


def main(per_target: int = 1) -> None:
    if not settings.has_api_key:
        print("Set ANTHROPIC_API_KEY first.")
        return
    bank_path = DATA / "seed_questions.json"
    bank = json.loads(bank_path.read_text()) if bank_path.exists() else []
    next_id = len(bank) + 1
    kept = 0
    for section, topic, diff in TARGETS:
        for _ in range(per_target):
            gq = generate_question(section, topic, diff)
            verdict = verify_question(gq, gq.answer)
            status = "KEPT" if verdict.agrees else "REJECTED"
            print(f"[{status}] {section}/{topic}: {gq.stem[:60]}...  ({verdict.reason})")
            if verdict.agrees:
                q = Question(id=f"g{next_id}", verified=True, **gq.model_dump())
                bank.append(q.model_dump())
                next_id += 1
                kept += 1
    bank_path.write_text(json.dumps(bank, indent=2))
    print(f"\nAdded {kept} verified questions. Bank now has {len(bank)}.")


if __name__ == "__main__":
    main()
