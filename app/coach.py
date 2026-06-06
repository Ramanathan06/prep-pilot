"""The Coach — reads your recent attempts and writes tomorrow's plan as structured
output. Run after a mock:  python -m app.coach
"""

from __future__ import annotations

import json
from pathlib import Path

import anthropic

from .config import settings
from .schemas import CoachPlan

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

COACH_SYSTEM = (
    "You are a sharp, encouraging placement-exam coach for an Indian student. Given a "
    "list of recent question attempts (section, topic, correct, seconds), diagnose the "
    "weak topics, the single most likely cause (concept gap vs too slow vs careless), a "
    "concrete 3-item plan for tomorrow, and one short morale line. Be specific and honest."
)


def coach_from_attempts(attempts: list[dict]) -> CoachPlan:
    client = anthropic.Anthropic()
    prompt = "RECENT ATTEMPTS:\n" + json.dumps(attempts, indent=2) + "\n\nDiagnose and plan."
    resp = client.messages.parse(
        model=settings.coach_model,
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": COACH_SYSTEM,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": prompt}],
        output_format=CoachPlan,
    )
    if resp.parsed_output is None:
        raise RuntimeError("Coach returned no plan.")
    return resp.parsed_output


def main() -> None:
    path = DATA / "attempts.json"
    if not path.exists():
        print("No attempts yet. Run a mock first:  python cli.py")
        return
    if not settings.has_api_key:
        print(f"Set ANTHROPIC_API_KEY to run the AI coach. Your attempts are saved at {path}")
        return
    attempts = json.loads(path.read_text())[-20:]  # last 20
    plan = coach_from_attempts(attempts)
    print("\n=== Coach ===")
    print("Weak topics:", ", ".join(plan.weak_topics) or "none yet")
    print("Likely cause:", plan.likely_cause)
    print("Tomorrow:")
    for i, t in enumerate(plan.tomorrow, 1):
        print(f"  {i}. {t}")
    print("\n" + plan.morale_line)


if __name__ == "__main__":
    main()
