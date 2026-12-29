import logging
from collections.abc import Callable
from datetime import date
from typing import Any

from ghostboard.boards import fetch_greenhouse, fetch_lever
from ghostboard.companies import Company, load_companies
from ghostboard.storage import raw_path, save_raw

logger = logging.getLogger(__name__)

FETCHERS: dict[str, Callable[[str], Any]] = {
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
}


def ingest(companies: list[Company], day: date) -> list[Company]:
    """Fetch and save every board. Return the companies that failed."""
    failed: list[Company] = []
    for company in companies:
        try:
            fetch = FETCHERS[company.ats]
            data = fetch(company.slug)
            save_raw(data, raw_path(company.ats, company.slug, day))
            logger.info("Saved %s", company.name)
        except Exception:
            logger.exception("Failed to ingest %s", company.name)
            failed.append(company)
    return failed


def main() -> int:
    """Fetch every configured board. Return 1 if any failed, otherwise 0."""
    logging.basicConfig(level=logging.INFO)
    companies = load_companies()
    failed = ingest(companies, date.today())
    logger.info("Saved %d of %d boards", len(companies) - len(failed), len(companies))
    return 1 if failed else 0
