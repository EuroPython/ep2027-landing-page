"""Site settings, loaded from content/config.toml."""

import tomllib
from pathlib import Path

from pydantic import BaseModel, Field


class Config(BaseModel):
    trailer_youtube_id: str = Field(pattern=r"^[\w-]{11}$")
    plausible_domain: str = Field(default="", pattern=r"^([\w-]+\.)+\w+$|^$")
    site_url: str = Field(pattern=r"^https://[\w.-]+$")
    blog_url: str = Field(pattern=r"^https://[\w.-]+$")
    title: str = Field(min_length=1, max_length=70)
    description: str = Field(min_length=1, max_length=170)
    og_image: str = Field(pattern=r"^img/[\w-]+\.jpg$")
    og_image_alt: str = Field(min_length=1)


def load_config(path: Path) -> Config:
    return Config(**tomllib.loads(path.read_text()))
