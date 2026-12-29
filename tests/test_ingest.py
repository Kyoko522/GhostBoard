from datetime import date
from pathlib import Path
from typing import Any

import httpx
import pytest

from ghostboard.companies import Company
from ghostboard.ingest import FETCHERS, ingest


def fake_fetch(slug: str) -> dict[str, Any]:
    """Pretend to fetch a board. The slug "broken" always fails."""
    if slug == "broken":
        raise httpx.ConnectError("server is down")
    return {"jobs": []}


def test_one_failure_does_not_stop_the_rest(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setitem(FETCHERS, "greenhouse", fake_fetch)
    monkeypatch.setattr("ghostboard.storage.RAW_DIR", tmp_path)
    broken = Company("Broken", "greenhouse", "broken")
    working = Company("Working", "greenhouse", "working")

    failed = ingest([broken, working], date(2026, 12, 29))

    folder = tmp_path / "date=2026-12-29" / "greenhouse"
    assert failed == [broken]
    assert (folder / "working.json").exists() is True
    assert (folder / "broken.json").exists() is False
