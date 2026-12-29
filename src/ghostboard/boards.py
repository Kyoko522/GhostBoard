from typing import Any

from ghostboard.http import get_json


def fetch_greenhouse(slug: str) -> dict[str, Any]:
    """Fetch a Greenhouse job board by its slug."""
    url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true"
    response: dict[str, Any] = get_json(url)
    return response


def fetch_lever(slug: str) -> list[dict[str, Any]]:
    """Fetch a Lever job board by its slug."""
    url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
    response: list[dict[str, Any]] = get_json(url)
    return response
