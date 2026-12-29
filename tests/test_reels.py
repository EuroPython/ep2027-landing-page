"""Tests for reels module."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from reels import load_reels


@pytest.fixture
def reels_toml(tmp_path: Path) -> Path:
    path = tmp_path / "reels.toml"
    path.write_text('[[day]]\nsrc = "a.jpg"\nwidth = 549\nposition = "top"\n\n[[day]]\nsrc = "b.jpg"\n')
    return path


def test_load_reels_two_photos_doubles_and_marks_copies(reels_toml):
    reels = load_reels(reels_toml)

    assert [p.src for p in reels["day"]] == ["a.jpg", "b.jpg", "a.jpg", "b.jpg"]
    assert [p.is_dup for p in reels["day"]] == [False, False, True, True]


def test_load_reels_omitted_fields_get_defaults(reels_toml):
    photo = load_reels(reels_toml)["day"][1]

    assert (photo.width, photo.position) == (799, "")


def test_load_reels_missing_src_raises_validation_error(tmp_path):
    path = tmp_path / "reels.toml"
    path.write_text("[[day]]\nwidth = 1\n")

    with pytest.raises(ValidationError):
        load_reels(path)
