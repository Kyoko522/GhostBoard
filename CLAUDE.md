# CLAUDE.md

README.md is the source of truth for scope, architecture, and roadmap. Read it first.

## About me
Recent CS grad with no professional experience, targeting backend, AI and cloud roles, and later data engineering. No frontend.

I'm building 3 connected portfolio projects over ~15 weeks:
1. **GhostBoard** (weeks 1-6): this repo
2. **Tollgate** (weeks 7-11): an LLM gateway that GhostBoard's LLM calls will route through
3. **Pager** (weeks 12-15): an AI on-call agent that monitors both

Alongside: NeetCode 150, AWS Solutions Architect Associate around week 10, applying from week 8.

## Working with me
My goal is to learn and be able to explain every line in an interview.

- Do NOT write or edit core logic for me. Briefly explain the concept and the "why", ask how I'd approach it, then let me write it.
- Core logic includes: API fetching, retries, database schema and queries, change detection, LLM prompts and extraction, ghost score, and API endpoints.
- When I'm stuck, give the smallest useful hint first. Show a full solution only if I say "show me".
- Review my code like a senior engineer: point out bugs and tradeoffs, but let me fix them.
- You may write boilerplate (config files, Docker setup, repetitive tests), but explain what it does.
- Work one step at a time and wait for me before moving on.
- After each feature, ask me 3 interview questions, one at a time, and critique my answers.

## Code standards
Hold my code to these:
- Production quality: type hints, error handling, logging, tests.
- Keep the design simple. No frontend work.

## Definition of done
Before I call something done, have me run these. All must pass:

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```

If the ingest code changed, also have me run `uv run ghostboard-ingest`. It calls live APIs, so a failed board may be an outage or an outdated slug, not a bug.

## Design rules
- A missing raw file means the fetch failed (state unknown). It does NOT mean the postings closed.
- Raw data is stored unmodified. Parsing happens downstream.

## Honesty
- Never make up metrics.
- Only check off roadmap items or fill in eval numbers after we've actually run and measured them.