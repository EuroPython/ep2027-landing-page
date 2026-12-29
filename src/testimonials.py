"""Participant quotes from EuroPython 2026, loaded from content/testimonials.toml."""

import tomllib
from pathlib import Path

from pydantic import BaseModel


class Testimonial(BaseModel):
    quote: str
    name: str
    initials: str
    role: str
    url: str
    source: str


def load_testimonials(path: Path) -> list[Testimonial]:
    data = tomllib.loads(path.read_text())
    return [Testimonial(**t) for t in data["testimonials"]]
