"""Community partners of EuroPython 2026, loaded from content/partners.toml."""

import tomllib
from pathlib import Path

from pydantic import BaseModel


class Partner(BaseModel):
    name: str
    url: str
    logo: str


def load_partners(path: Path) -> list[Partner]:
    data = tomllib.loads(path.read_text())
    return [Partner(**p) for p in data["partners"]]
