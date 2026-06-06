"""The moat: independently re-solve a generated question and check the proposed
answer. A question is only allowed into the bank if the verifier agrees.

This is a direct descendant of the InboxZero eval harness — same LLM-as-judge shape,
pointed at question correctness instead of triage quality.
"""

from __future__ import annotations

import anthropic

from .config import settings
from .schemas import GeneratedQuestion, Verdict

VERIFY_SYSTEM = (
    "You are a meticulous grader. You are given a multiple-choice question and its "
    "options. Solve it independently from scratch, WITHOUT trusting any provided "
    "answer. Return your own 0-based answer index as a string, whether it agrees with "
    "the proposed answer, and a one-line reason. Be conservative: if the question is "
    "ambiguous, or no single option is clearly correct, set agrees=false."
)


def verify_question(q: GeneratedQuestion, proposed_index: str) -> Verdict:
    client = anthropic.Anthropic()
    opts = "\n".join(f"{i}. {o}" for i, o in enumerate(q.options))
    prompt = (
        f"QUESTION:\n{q.stem}\n\nOPTIONS (0-based):\n{opts}\n\n"
        f"PROPOSED answer index: {proposed_index}\n"
        "Solve it yourself, then judge."
    )
    resp = client.messages.parse(
        model=settings.verify_model,
        max_tokens=2048,
        system=[
            {
                "type": "text",
                "text": VERIFY_SYSTEM,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": prompt}],
        output_format=Verdict,
    )
    if resp.parsed_output is None:
        raise RuntimeError("Verifier returned no verdict.")
    return resp.parsed_output
