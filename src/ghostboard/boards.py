from typing import Any

from ghostboard.http import get_json


def fetch_greenhouse(slug: str) -> dict[str, Any]:
    """Fetch a Greenhouse job board by its slug."""
    url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"
    response = get_json(url)
    return response
