import json
from datetime import date
from pathlib import Path

from ghostboard.storage import raw_path, save_raw


def test_raw_path() -> None:
    path = raw_path("greenhouse", "example-slug", date(2026, 12, 29))
    assert path == Path("data/raw/date=2026-12-29/greenhouse/example-slug.json")


def test_save_raw(tmp_path: Path) -> None:
    path = tmp_path / "greenhouse" / "stripe.json"
    data = {"jobs": [{"title": "Engineer"}]}

    save_raw(data, path)

    assert json.loads(path.read_text()) == data
