"""Limites da política de qualidade e validações puras."""

import runpy
from pathlib import Path

import pytest

import bootstrap

pytestmark = pytest.mark.unit
ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("value", [0, 89.99, 90, 90.001, 100])
def test_threshold(value):
    check = runpy.run_path(str(ROOT / "scripts/check-quality"))["require_coverage"]
    if value <= 90:
        with pytest.raises(SystemExit):
            check(value)
    else:
        check(value)


@pytest.mark.parametrize("value, expected", [(" V2 ", "v2"), ("7", "v7"), ("v1", "v1")])
def test_versions(value, expected):
    assert bootstrap._normalize_api_version(value) == expected


def test_invalid_version():
    with pytest.raises(ValueError):
        bootstrap._normalize_api_version("invalid")
