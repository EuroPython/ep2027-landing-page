"""Tests for build module."""

import re
from pathlib import Path

import pytest

from build import CONTENT, ROOT, build_all, render
from config import load_config
from reels import load_reels

# Expected page order. hero and footer carry #top and #footer-title instead of a section id.
_SECTION_IDS = [
    "top",
    "trailer",
    "week",
    "more-than-talks",
    "hallway",
    "evenings",
    "testimonials",
    "venue",
    "krakow",
    "tickets",
    "aid",
    "partners",
    "sponsors",
    "faq",
    "footer-title",
]
_PARTIALS = sorted(p.name for p in (ROOT / "src" / "templates" / "_partials").glob("*.html"))
_IMG_REF = re.compile(r'(?:src|href)="(img/[^"]+)"')


@pytest.fixture(scope="module")
def build_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("build")
    build_all(out)
    return out


@pytest.fixture(scope="module")
def html(build_dir: Path) -> str:
    return (build_dir / "index.html").read_text()


def test_build_all_default_writes_page_css_and_js(build_dir):
    page = (build_dir / "index.html").read_text()
    css = (build_dir / "style.css").read_text()
    js = (build_dir / "script.js").read_text()

    assert page.startswith("<!DOCTYPE html>")
    assert '<link rel="stylesheet" href="style.css">' in page
    assert '<script src="script.js" defer></script>' in page
    assert "<script>" not in page
    assert css.strip()
    assert js.strip()


def test_build_all_sections_in_expected_order(html):
    positions = [html.index(f'id="{section_id}"') for section_id in _SECTION_IDS]

    assert positions == sorted(positions)


def test_build_all_image_refs_all_exist(build_dir, html):
    refs = set(_IMG_REF.findall(html))

    missing = sorted(ref for ref in refs if not (build_dir / ref).is_file())

    assert refs
    assert missing == []


def test_build_all_public_images_all_referenced(html):
    refs = set(_IMG_REF.findall(html))
    # The footer photo reels are hidden for now; their photos still count as used.
    refs |= {p.src for reel in load_reels(CONTENT / "reels.toml").values() for p in reel}
    public = ROOT / "public"
    files = {str(p.relative_to(public)) for p in (public / "img").rglob("*") if p.is_file()}

    unused = sorted(files - refs)

    assert unused == []


def test_build_all_trailer_link_uses_configured_id(html):
    video_id = load_config(CONTENT / "config.toml").trailer_youtube_id

    assert f'href="https://www.youtube.com/watch?v={video_id}"' in html


@pytest.mark.parametrize("name", _PARTIALS)
def test_render_partial_alone_renders_html(name):
    html = render(f"_partials/{name}")

    assert html.lstrip().startswith("<")
