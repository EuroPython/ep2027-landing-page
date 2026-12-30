"""Tests for structured_data module."""

import json

import pytest

from build import CONTENT
from config import load_config
from structured_data import event_json_ld


@pytest.fixture
def config():
    return load_config(CONTENT / "config.toml")


def test_event_json_ld_default_has_event_dates(config):
    event = json.loads(event_json_ld(config))

    assert event["@type"] == "Event"
    assert (event["startDate"], event["endDate"]) == ("2027-07-19", "2027-07-25")


def test_event_json_ld_script_end_tag_is_escaped(config):
    config = config.model_copy(update={"description": "</script><b>&"})

    json_ld = event_json_ld(config)

    assert "</script>" not in json_ld
    assert json.loads(json_ld)["description"] == "</script><b>&"
