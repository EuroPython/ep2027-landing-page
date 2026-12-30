#!/usr/bin/env python3
"""Assemble the EuroPython 2027 landing page into build/ using Jinja2."""

import os
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from config import load_config
from partners import load_partners
from reels import load_reels
from structured_data import event_json_ld
from testimonials import load_testimonials

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "src" / "content"


def build_all(out: Path = ROOT / "build") -> None:
    """Copy public/ into out/ and render the home and 404 pages into out/."""
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(ROOT / "public", out)
    (out / "index.html").write_text(render("pages/index.html"))
    (out / "404.html").write_text(render("pages/404.html"))
    print(f"built {out}")


def render(template: str) -> str:
    """Render one template, page or partial, with the page data."""
    env = Environment(
        loader=FileSystemLoader(ROOT / "src" / "templates"),
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=True,
    )
    config = load_config(CONTENT / "config.toml")
    reels = load_reels(CONTENT / "reels.toml")
    return env.get_template(template).render(
        config=config,
        is_preview=os.environ.get("EP_PREVIEW") == "1",
        event_json_ld=event_json_ld(config),
        testimonials=load_testimonials(CONTENT / "testimonials.toml"),
        partners=load_partners(CONTENT / "partners.toml"),
        day_reel=reels["day"],
        night_reel=reels["night"],
        git_version=os.environ.get("GIT_VERSION", "unknown"),
        build_timestamp=os.environ.get("TIMESTAMP", "unknown"),
    )


if __name__ == "__main__":
    build_all()
