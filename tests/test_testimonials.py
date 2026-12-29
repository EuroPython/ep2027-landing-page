"""Tests for testimonials module."""

import pytest
from pydantic import ValidationError

from build import CONTENT
from testimonials import load_testimonials


def test_load_testimonials_content_file_loads_all():
    testimonials = load_testimonials(CONTENT / "testimonials.toml")

    assert len(testimonials) == 12


def test_load_testimonials_missing_quote_raises_validation_error(tmp_path):
    path = tmp_path / "testimonials.toml"
    path.write_text('[[testimonials]]\nname = "A"\ninitials = "A"\nrole = "r"\nurl = "u"\nsource = "s"\n')

    with pytest.raises(ValidationError):
        load_testimonials(path)
