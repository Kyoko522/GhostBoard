import json
from datetime import date
from pathlib import Path
from typing import Any

RAW_DIR = Path("data/raw")


def raw_path(ats: str, slug: str, day: date) -> Path:
    """Return where a board's raw JSON is stored for a given day."""
    return RAW_DIR / f"date={day}" / ats / f"{slug}.json"


def save_raw(data: Any, path: Path) -> None:
    """Save raw JSON data to a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
