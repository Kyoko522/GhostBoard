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

## Data model (initial)

- `companies`: id, name, ats (greenhouse/lever), board_slug
- `postings`: id, company_id, external_id, title, location, url, first_seen_at, last_seen_at, closed_at, repost_count
- `posting_snapshots`: id, posting_id, captured_at, description_hash, raw_s3_path
- `posting_extractions`: posting_id, snapshot_id, yoe_min, seniority, stack[], remote_type, salary_min, salary_max, title_mismatch, model, extracted_at
- `ghost_scores`: posting_id, score, signals (jsonb), scored_at

---

## Getting started

```bash
git clone https://github.com/<your-username>/ghostboard.git
cd ghostboard
cp .env.example .env        # add your LLM API key and AWS settings
docker compose up -d        # Postgres + Airflow + API
```

- Airflow UI: http://localhost:8080
- API docs: http://localhost:8000/docs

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

- [ ] **Week 1**: Fetch postings for 20 companies from Greenhouse and Lever with retries and logging
- [ ] **Week 2**: Postgres schema, idempotent loads, content hashing, change tracking
- [ ] **Week 3**: LLM extraction with Pydantic validation and retries, pytest tests, start the labeled eval set
- [ ] **Week 4**: Airflow DAG (ingest → S3 → Postgres → extract) in Docker Compose
- [ ] **Week 5**: Ghost score, dbt models, FastAPI endpoints, run the eval
- [ ] **Week 6**: Deploy to AWS with Terraform (EC2, RDS, S3), GitHub Actions CI, final README numbers

### Related projects
- **Tollgate**: a cost-aware LLM gateway (caching, rate limits, failover, PII redaction). GhostBoard's LLM calls will route through it.
- **Pager**: an AI on-call agent that diagnoses outages in GhostBoard and Tollgate.

---

## License

MIT
