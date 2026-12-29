"""Tests for partners module."""

from build import CONTENT
from partners import load_partners


def test_load_partners_content_file_loads_all():
    partners = load_partners(CONTENT / "partners.toml")

    assert len(partners) == 29
