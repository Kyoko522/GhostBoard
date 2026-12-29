from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Posting:
    external_id: str
    title: str
    location: str | None
    url: str


def parse_greenhouse(data: dict[str, Any]) -> list[Posting]:
    """Convert a raw Greenhouse board into postings."""
    return [
        Posting(
            external_id=str(job["id"]),
            title=job["title"],
            location=job["location"]["name"],
            url=job["absolute_url"],
        )
        for job in data["jobs"]
    ]


def parse_lever(data: list[dict[str, Any]]) -> list[Posting]:
    """Convert a raw Lever board into postings."""
    return [
        Posting(
            external_id=job["id"],
            title=job["text"],
            location=job["categories"].get("location"),
            url=job["hostedUrl"],
        )
        for job in data
    ]
