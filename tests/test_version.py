"""CONN-ERPNEXT-AGENT-R001: the connector reports its released version."""

import tomllib
from pathlib import Path

import pytest

from erpnext_agent.api_client import __version__

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R001")
def test_reported_version_matches_the_released_package():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert __version__ == project["version"]
