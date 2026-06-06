"""Configuration — model selection via env, mirroring the InboxZero pattern.

Defaults to the strongest model (Claude Opus 4.8). You can drop any stage to a
cheaper model with an env var when cost matters, e.g.:

    export PREPPILOT_GEN_MODEL=claude-haiku-4-5     # cheap bulk question generation
    export PREPPILOT_VERIFY_MODEL=claude-sonnet-4-6 # solid, cheaper verification

The offline mock runner (cli.py) needs no model and no API key at all.
"""

from __future__ import annotations

import os


class Settings:
    def __init__(self) -> None:
        default = os.getenv("PREPPILOT_MODEL", "claude-opus-4-8")
        self.gen_model = os.getenv("PREPPILOT_GEN_MODEL", default)
        self.verify_model = os.getenv("PREPPILOT_VERIFY_MODEL", default)
        self.coach_model = os.getenv("PREPPILOT_COACH_MODEL", default)
        self.data_dir = os.getenv("PREPPILOT_DATA_DIR", "data")

    @property
    def has_api_key(self) -> bool:
        return bool(os.getenv("ANTHROPIC_API_KEY"))


settings = Settings()
