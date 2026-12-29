import tomllib
from dataclasses import dataclass
from pathlib import Path

COMPANIES_FILE = Path("config/companies.toml")


@dataclass(frozen=True)
class Company:
    name: str
    ats: str
    slug: str


def load_companies(path: Path = COMPANIES_FILE) -> list[Company]:
    """Load companies from a TOML file."""
    config = tomllib.loads(path.read_text())
    return [Company(**item) for item in config["companies"]]
