"""Tests for sponsors module."""

from pathlib import Path

import pytest

from build import CONTENT
from sponsors import load_sponsors


def _write_sponsor(
    root: Path,
    slug: str,
    frontmatter: str,
    logo: str | None = None,
    body: str = "Body.",
) -> Path:
    folder = root / slug
    folder.mkdir(parents=True)
    (folder / "index.md").write_text(f"---\n{frontmatter}\n---\n\n{body}\n")
    if logo:
        (folder / logo).write_text("<svg/>")
    return folder


def test_load_sponsors_content_dir_loads_without_errors():
    tiers = load_sponsors(CONTENT / "sponsors")

    assert tiers


def test_load_sponsors_missing_dir_returns_empty(tmp_path):
    assert load_sponsors(tmp_path / "missing") == {}


def test_load_sponsors_orders_tiers_and_parses_page_content(tmp_path):
    _write_sponsor(tmp_path, "acme", 'name: "Acme"\nurl: "https://acme.example"\ntier: Gold', "acme.svg")
    folder = _write_sponsor(
        tmp_path,
        "zeta",
        (
            'name: "Zeta"\nurl: "https://zeta.example"\ntier: Platinum\npage: true\n'
            'socials:\n  linkedin: "https://linkedin.example"\n  github:\n  instagram: "https://ig.example"'
        ),
        "logo.png",
        body="# About Zeta\n\nVisit https://zeta.example/jobs.",
    )
    (folder / "display.png").write_bytes(b"png")

    tiers = load_sponsors(tmp_path)

    assert list(tiers) == ["Platinum", "Gold"]
    zeta = tiers["Platinum"][0]
    assert zeta.has_page is True
    assert zeta.display == "img/sponsors/zeta-display.png"
    assert list(zeta.socials) == ["LinkedIn", "Instagram"]
    assert "<h2>About Zeta</h2>" in zeta.body_html
    assert '<a href="https://zeta.example/jobs">https://zeta.example/jobs</a>' in zeta.body_html
    assert tiers["Gold"][0].has_page is False


@pytest.mark.parametrize("logo", ["acme.svg", "logo.png", "logo.webp"])
def test_load_sponsors_logo_resolves_supported_variants(tmp_path, logo):
    _write_sponsor(tmp_path, "acme", 'name: "Acme"\nurl: "https://acme.example"\ntier: Gold', logo)

    tiers = load_sponsors(tmp_path)

    assert tiers["Gold"][0].logo == f"img/sponsors/acme{Path(logo).suffix}"


def test_load_sponsors_missing_logo_raises_file_not_found(tmp_path):
    _write_sponsor(tmp_path, "acme", 'name: "Acme"\nurl: "https://acme.example"\ntier: Gold')

    with pytest.raises(FileNotFoundError):
        load_sponsors(tmp_path)


def test_load_sponsors_unknown_tier_raises_value_error(tmp_path):
    _write_sponsor(tmp_path, "acme", 'name: "Acme"\nurl: "https://acme.example"\ntier: Titanium', "logo.svg")

    with pytest.raises(ValueError, match="Unknown sponsor tier"):
        load_sponsors(tmp_path)
