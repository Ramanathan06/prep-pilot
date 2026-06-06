"""Generate a fresh exam question with Claude, returned as a validated Pydantic
object via structured outputs (`messages.parse` + `output_format`).

Generated questions are NEVER served directly — they go through verify.py first.
"""

from __future__ import annotations

import anthropic

from .config import settings
from .schemas import GeneratedQuestion

GEN_SYSTEM = (
    "You are an expert setter for Indian campus placement exams (NxtWave / company "
    "online-assessment format). Write ONE multiple-choice question for the requested "
    "section, topic, and difficulty.\n"
    "Rules: exactly 4 options; exactly one is correct; 'answer' is the 0-based index "
    "of the correct option as a string ('0'..'3'); 'shortcut' is the fastest method to "
    "solve it under time pressure; keep all numbers clean; do not reproduce a "
    "well-known textbook question verbatim."
)


def generate_question(
    section: str, topic: str, difficulty: str = "medium"
) -> GeneratedQuestion:
    client = anthropic.Anthropic()
    prompt = (
        f"Section: {section}\nTopic: {topic}\nDifficulty: {difficulty}\n"
        "Write the question now."
    )
    resp = client.messages.parse(
        model=settings.gen_model,
        max_tokens=2048,
        # Stable instructions go in a cached system block (InboxZero pattern).
        system=[
            {
                "type": "text",
                "text": GEN_SYSTEM,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": prompt}],
        output_format=GeneratedQuestion,
    )
    if resp.parsed_output is None:
        raise RuntimeError("Generation returned no structured question.")
    return resp.parsed_output
