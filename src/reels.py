"""Footer photo reels, loaded from content/reels.toml."""

import tomllib
from pathlib import Path

from pydantic import BaseModel


class ReelPhoto(BaseModel):
    src: str
    width: int = 799
    position: str = ""
    is_dup: bool = False


def load_reels(path: Path) -> dict[str, list[ReelPhoto]]:
    data = tomllib.loads(path.read_text())
    return {name: _doubled([ReelPhoto(**p) for p in photos]) for name, photos in data.items()}


def _doubled(photos: list[ReelPhoto]) -> list[ReelPhoto]:
    return photos + [p.model_copy(update={"is_dup": True}) for p in photos]
