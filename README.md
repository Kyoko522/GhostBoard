# GhostBoard 👻

**Detects ghost jobs and hidden experience requirements in tech job postings.**

Junior engineers spend months applying to postings that are never filled, or that carry a "junior" title but quietly require 3–5 years of experience. GhostBoard ingests postings from hundreds of companies every day, tracks how each posting changes over time, uses an LLM to extract the *real* requirements, and scores every posting on how likely it is to be a ghost job.

> Status: 🚧 In development (see [Roadmap](#roadmap))

---

## What it does

- **Daily ingestion** of job postings from public Greenhouse and Lever job-board APIs (no HTML scraping)
- **Change tracking**: first seen, last seen, edits (content hashing), closings, and reposts
- **LLM extraction** of structured requirements: true years of experience, seniority, tech stack, remote/hybrid, salary range, and whether the title matches the requirements
- **Ghost score**: an explainable 0–1 score per posting, based on how long it has been open, repost count, vague descriptions, missing salary where it is legally required, and title/requirement mismatch
- **Evaluation**: extraction accuracy measured against a hand-labeled set of 150 postings
- **API** for filtering postings and pulling weekly market reports

### Example requests

```http
GET /jobs?role=backend&max_yoe=2&ghost_score_lt=0.3
GET /jobs/{id}
GET /report/weekly
```

---

## Architecture

```
Greenhouse / Lever APIs
        │
        ▼
 Airflow DAG (daily)
  ├─ 1. ingest      → raw JSON to S3 (s3://ghostboard/raw/date=YYYY-MM-DD/)
  ├─ 2. load        → Postgres (postings, snapshots, change tracking)
  ├─ 3. extract     → LLM structured extraction (new/changed postings only)
  ├─ 4. score       → ghost score
  └─ 5. transform   → dbt reporting models
        │
        ▼
   FastAPI service  →  /jobs, /report/weekly, /docs
```

The pipeline is **idempotent**: rerunning any day produces no duplicate data.

---

## System design

This section covers what is built so far. The diagram above shows the target architecture.

### Data flow today

```
config/companies.toml          20 companies (12 Greenhouse, 8 Lever)
        │
        ▼
ghostboard-ingest              ingest.py: one board at a time, failures isolated
        │
        ├─ boards.py           builds the URL for each job-board system
        ├─ http.py             GET with retries and exponential backoff
        └─ storage.py          writes the raw JSON
        │
        ▼
data/raw/date=YYYY-MM-DD/<ats>/<slug>.json
        │
        ▼  (in progress)
PostgreSQL                     companies, postings
```

### Design decisions

| Decision | Why | Tradeoff |
|---|---|---|
| **Retry only temporary failures** (timeouts, connection errors, 408, 429, 500, 502, 503, 504), up to 3 attempts with 1s and 2s waits | Waiting can't fix a 404, and constant retries add load to a struggling server | Ignores `Retry-After` and adds no jitter, which is acceptable at 20 boards a day |
| **Isolate failures per board** | One broken board must not stop the others. Failures are logged, and the command exits with code 1 so a scheduler can detect them | A run can partly succeed, so later steps must handle missing boards |
| **A missing raw file means "unknown", not "no jobs"** | Otherwise an outage would look like every posting closing at once | Closings are detected late when a board can't be fetched |
| **Store raw JSON before parsing** | A parsing bug can be fixed and rerun on the original data. Past days can't be fetched again | Uses more storage |
| **Partition raw files by date first** | The pipeline loads or reruns one day at a time, and the layout maps directly to S3 | Reading one company's history touches many folders |
| **One file per board per day** | Rerunning a day replaces files instead of duplicating them (idempotent) | Only the latest fetch of each day is kept |
| **Fetch boards one at a time** | Simple and gentle on the APIs | Slower than fetching in parallel |

### Database design

Defined in [`sql/schema.sql`](sql/schema.sql).

- **`companies`** is unique on `(ats, slug)`, because the same slug can exist in both systems.
- **`postings`** is unique on `(company_id, external_id)`, so loading the same day twice can't create duplicates.
- **`external_id` is `TEXT`**, because Greenhouse uses numbers and Lever uses UUIDs.
- **`closed_at` is nullable**: empty means the posting is still open.

---

## Tech stack

| Layer | Tools |
|---|---|
| Language | Python 3.12 |
| Orchestration | Apache Airflow |
| Storage | AWS S3 (raw), PostgreSQL on AWS RDS |
| Transformations | dbt |
| AI | Claude / OpenAI API, Pydantic for schema validation |
| API | FastAPI |
| Infrastructure | Docker, Docker Compose, Terraform, AWS EC2 |
| CI/CD | GitHub Actions, pytest |

---

## Data model (target)

- `companies`: id, name, ats (greenhouse/lever), board_slug
- `postings`: id, company_id, external_id, title, location, url, first_seen_at, last_seen_at, closed_at, repost_count
- `posting_snapshots`: id, posting_id, captured_at, description_hash, raw_s3_path
- `posting_extractions`: posting_id, snapshot_id, yoe_min, seniority, stack[], remote_type, salary_min, salary_max, title_mismatch, model, extracted_at
- `ghost_scores`: posting_id, score, signals (jsonb), scored_at

---

## Getting started

Requires [uv](https://docs.astral.sh/uv/) and Docker.

```bash
git clone https://github.com/Kyoko522/GhostBoard.git
cd GhostBoard
uv sync                     # install dependencies
uv run ghostboard-ingest    # fetch all boards into data/raw/
```

Start the local database and create the tables:

```bash
docker compose up -d --wait
docker compose exec -T postgres psql -U ghostboard -d ghostboard < sql/schema.sql
```

Run the checks:

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```

Airflow and the API will be added to Docker Compose in later weeks.

---

## Evaluation

| Metric | Result |
|---|---|
| YOE extraction accuracy (150 labeled postings) | _TBD_ |
| Seniority classification accuracy | _TBD_ |
| LLM cost per 1K postings | _TBD_ |
| Share of LLM calls skipped (unchanged postings) | _TBD_ |

## Findings

_Coming soon: e.g. what % of junior-titled backend roles actually require 3+ years of experience._

---

## Roadmap

- [x] **Week 1**: Fetch postings for 20 companies from Greenhouse and Lever with retries and logging
- [ ] **Week 2**: Postgres schema, idempotent loads, content hashing, change tracking
- [ ] **Week 3**: LLM extraction with Pydantic validation and retries, pytest tests, start the labeled eval set
- [ ] **Week 4**: Airflow DAG (ingest → S3 → Postgres → extract) in Docker Compose
- [ ] **Week 5**: Ghost score, dbt models, FastAPI endpoints, run the eval
- [ ] **Week 6**: Deploy to AWS with Terraform (EC2, RDS, S3), GitHub Actions CI, final README numbers

---

## License

MIT
