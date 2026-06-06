# PrepPilot

**An adaptive, format-faithful mock-test engine for Indian placement exams.**
Not a static question bank — a coach that generates *verified* questions to your
exact exam format, hunts your weak spots, and rebuilds tomorrow's practice around them.

Built for the NxtWave / campus placement format (Quantitative Aptitude, Logical
Reasoning, Verbal & English, Coding/DSA, and CS fundamentals) — MCQs under time pressure.

---

## Why this exists

Generic AI tutors and static banks (IndiaBix, PrepInsta, GeeksforGeeks) don't:

- generate **fresh, format-faithful** questions on demand (so you never run dry),
- **verify** every generated question is actually correct before showing it,
- adapt to **your** weak topics, or
- run **timed mocks** and diagnose *why* you missed (concept gap vs too slow vs careless).

PrepPilot does. The interesting engineering is the **generate → verify → store**
pipeline: a question is only allowed into the bank if an independent solver agrees
with its answer. That's the moat — and the part that screams "real AI engineer."

```
  CONTENT PIPELINE          generate (Claude)  ->  verify (independent re-solve)  ->  store if agreed
                                                                                          |
  PRACTICE      adaptive selector (weak-first + spaced repetition)  ->  timed mock runner |
                                                |                                          v
                                                +------ updates mastery <----- the Coach (diagnose + plan)
```

## Quick start (offline — no API key needed)

The timed mock runner uses a hand-verified seed bank and runs with zero setup:

```bash
cd prep-pilot
python3 -m pip install -r requirements.txt   # only pydantic is needed for the offline CLI
python3 cli.py                # 5 adaptive questions, timed + scored
python3 cli.py -n 10          # 10 questions
python3 cli.py -s quant cs    # only Quant + CS fundamentals
python3 scripts/diagnostic.py # one timed question per section + a weak-spot readout
```

It times each answer, scores you, shows the **fastest shortcut** for every question,
and saves your progress (`data/mastery.json`, `data/attempts.json`) so the selector
gets smarter and the Coach can plan tomorrow.

## AI features (need an API key)

```bash
cp .env.example .env          # add ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY=sk-ant-...

python3 -m app.coach          # diagnose your last mock + plan tomorrow
python3 scripts/build_bank.py # generate -> verify -> grow the question bank
```

## How it's built

| Module | Role |
|---|---|
| `app/schemas.py` | Pydantic models — single source of truth, handed straight to Claude's structured outputs |
| `app/store.py` | Loads the bank; persists mastery + attempts (JSON now, SQLite/pgvector later) |
| `app/selector.py` | Adaptive selection: weaker mastery and unseen topics get picked more |
| `app/generate.py` | `messages.parse(output_format=...)` -> a validated `GeneratedQuestion` |
| `app/verify.py` | Independently re-solves the question; only `agrees=True` ones are kept (LLM-as-judge) |
| `app/coach.py` | Reads recent attempts -> structured `CoachPlan` (weak topics, cause, tomorrow's plan) |
| `app/runner.py` | Shared question display / grading / review used by the CLI and diagnostic |
| `cli.py` | The timed mock runner — fully offline |
| `scripts/diagnostic.py` | Day-1 diagnostic: one timed question per section + weak-spot readout |
| `scripts/build_bank.py` | The generate -> verify -> store content pipeline |

**Stack:** Python + Pydantic + the Anthropic SDK (`claude-opus-4-8` by default;
set `PREPPILOT_GEN_MODEL=claude-haiku-4-5` etc. to cut cost on bulk generation).
Structured outputs via `client.messages.parse(..., output_format=PydanticModel)`,
prompt caching on the stable system prompts.

## Quality / honesty

- Generated questions are **never served unverified** — `verified=False` is a hard gate.
- The seed bank in `data/seed_questions.json` is hand-checked, with the fast shortcut on each.
- The verifier is itself an LLM, so it's a strong signal, not ground truth — keep a
  golden set and track the agreement rate as the headline metric.

## Roadmap

- **v1 (here):** schemas, verified seed bank, adaptive timed runner, Coach.
- **v2:** generate→verify pipeline at scale, semantic dedup of questions (pgvector),
  a web test-runner UI, a real coding judge that executes hidden tests.
- **v3:** company-specific mock packs, analytics, accounts, cohort leaderboards.

---

*Built by Ramanathan M as a from-scratch agentic + structured-output system —
and as a tool to prep for the NxtWave placement exam it's modelled on.*
