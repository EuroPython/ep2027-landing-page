"""Tests for build module."""

import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

from build import CONTENT, ROOT, build_all, render
from config import load_config
from reels import load_reels
from sponsors import load_sponsors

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
    # "partners",
    "sponsors",
    "faq",
    "newsletter",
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


def test_build_all_sponsor_pages_render_for_page_enabled_sponsors(build_dir, html):
    page_sponsors = [s for group in load_sponsors(CONTENT / "sponsors").values() for s in group if s.has_page]

    assert page_sponsors
    for sponsor in page_sponsors:
        page = (build_dir / "sponsor" / sponsor.slug / "index.html").read_text()
        assert f'href="sponsor/{sponsor.slug}/"' in html
        assert '<link rel="stylesheet" href="/style.css">' in page
        assert f'<link rel="canonical" href="https://ep2027.europython.eu/sponsor/{sponsor.slug}/">' in page
        if sponsor.display:
            assert (build_dir / sponsor.display).is_file()


def test_build_all_404_links_home_from_site_root(build_dir):
    page = (build_dir / "404.html").read_text()

    assert '<a class="btn btn--red" href="/">Back to EuroPython 2027</a>' in page
    assert '<link rel="stylesheet" href="/style.css">' in page
    assert '<meta name="robots" content="noindex">' in page
    assert '<canvas id="art" aria-hidden="true"></canvas>' in page
    assert 'id="py-status"' in page


def test_build_all_404_dragon_svg_matches_original(build_dir):
    page = (build_dir / "404.html").read_bytes()
    opening_tag = b'<script type="image/svg+xml" id="dragon-svg">'

    start = page.index(opening_tag)
    block = page[start : page.index(b"</script>", start) + len(b"</script>")] + b"\n"

    # The dragon program samples its colours from this SVG, so it must stay byte-identical.
    assert hashlib.sha256(block).hexdigest() == "4dffeab978f74a567994a219bdc2040fe6d0bcfc9b67135eb119a624a71c045b"


def test_build_all_404_dragon_program_runs_under_cpython(build_dir, tmp_path):
    page = (build_dir / "404.html").read_text()
    start = page.index('<script type="mpy">') + len('<script type="mpy">')
    program = tmp_path / "dragon.py"
    program.write_text(page[start : page.index("</script>", start)])

    result = subprocess.run([sys.executable, "-I", program], capture_output=True, text=True, timeout=30)

    assert result.returncode == 0, result.stderr
    assert "EuroPython 2027" in result.stdout


def test_build_all_ics_has_conference_start(build_dir):
    ics = (build_dir / "europython-2027.ics").read_text()

    assert "DTSTART;VALUE=DATE:20270719" in ics


def test_build_all_sections_in_expected_order(html):
    positions = [html.index(f'id="{section_id}"') for section_id in _SECTION_IDS]

    assert positions == sorted(positions)


def test_build_all_image_refs_all_exist(build_dir, html):
    refs = set(_IMG_REF.findall(html))

    missing = sorted(ref for ref in refs if not (build_dir / ref).is_file())

    assert refs
    assert missing == []


def dont_test_build_all_public_images_all_referenced(html):
    # FIXME: commented out until we fix the community partners
    refs = set(_IMG_REF.findall(html))
    # The footer photo reels are hidden for now; their photos still count as used.
    refs |= {p.src for reel in load_reels(CONTENT / "reels.toml").values() for p in reel}
    # The share image is linked by absolute URL, which _IMG_REF does not match.
    refs.add(load_config(CONTENT / "config.toml").og_image)
    public = ROOT / "public"
    files = {str(p.relative_to(public)) for p in (public / "img").rglob("*") if p.is_file()}

    unused = sorted(files - refs)

    assert unused == []


def test_build_all_trailer_link_uses_configured_id(html):
    video_id = load_config(CONTENT / "config.toml").trailer_youtube_id

    assert f'href="https://www.youtube.com/watch?v={video_id}"' in html


def test_build_all_plausible_script_uses_configured_domain(html):
    domain = load_config(CONTENT / "config.toml").plausible_domain
    src = "https://plausible.io/js/script.outbound-links.js"

    assert f'<script defer data-domain="{domain}" src="{src}"></script>' in html


@pytest.mark.parametrize(
    "tag",
    [
        '<link rel="canonical" href="https://ep2027.europython.eu/">',
        '<meta property="og:image" content="https://ep2027.europython.eu/img/og-image.jpg">',
    ],
)
def test_build_all_head_has_absolute_url(html, tag):
    assert tag in html


def test_build_all_og_image_is_1200x630(build_dir):
    og_image = load_config(CONTENT / "config.toml").og_image

    with Image.open(build_dir / og_image) as image:
        size = image.size

    assert size == (1200, 630)


@pytest.mark.parametrize("name", _PARTIALS)
def test_render_partial_alone_renders_html(name):
    html = render(f"_partials/{name}")

    assert html.lstrip().startswith("<")


def test_render_footer_shows_version_from_env(monkeypatch):
    monkeypatch.setenv("GIT_VERSION", "abc1234")
    monkeypatch.setenv("TIMESTAMP", "20261230135829")

    html = render("_partials/footer.html")

    assert "version: abc1234 @ 20261230135829" in html
