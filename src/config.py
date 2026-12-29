"""Site settings, loaded from content/config.toml."""

import tomllib
from pathlib import Path

from pydantic import BaseModel, Field


class Config(BaseModel):
    trailer_youtube_id: str = Field(pattern=r"^[\w-]{11}$")


def load_config(path: Path) -> Config:
    return Config(**tomllib.loads(path.read_text()))
