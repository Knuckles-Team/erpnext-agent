"""The Frappe guard app is its own distribution (CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013)."""

from __future__ import annotations

import email
import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_SKIP = shutil.ignore_patterns(
    ".venv", ".git", "build", "dist", "*.egg-info", "__pycache__", ".pytest_cache"
)


def _build(source: Path, work: Path) -> zipfile.ZipFile:
    tree = work / source.name
    shutil.copytree(source, tree, ignore=_SKIP)
    out = work / f"dist-{source.name}"
    subprocess.run(
        ["uv", "build", "--wheel", "--out-dir", str(out)],
        cwd=tree,
        check=True,
        capture_output=True,
        timeout=600,
    )
    return zipfile.ZipFile(next(out.glob("*.whl")))


def _top_level(wheel: zipfile.ZipFile) -> set[str]:
    return {
        name.split("/")[0]
        for name in wheel.namelist()
        if not name.split("/")[0].endswith(".dist-info")
    }


def _metadata(wheel: zipfile.ZipFile):
    name = next(n for n in wheel.namelist() if n.endswith(".dist-info/METADATA"))
    return email.message_from_bytes(wheel.read(name))


# spec: CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013
@pytest.mark.spec("CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013")
def test_the_two_wheels_each_install_only_their_own_package(tmp_path: Path) -> None:
    connector = _build(ROOT, tmp_path)
    guard = _build(ROOT / "frappe_app", tmp_path)

    assert _top_level(connector) == {"erpnext_agent"}
    assert _top_level(guard) == {"scion_erp_guard"}

    connector_requirements = _metadata(connector).get_all("Requires-Dist")
    assert any(r.startswith("scion-erp-guard") for r in connector_requirements), (
        connector_requirements
    )
    versions = {
        tomllib.loads((path / "pyproject.toml").read_text())["project"]["version"]
        for path in (ROOT, ROOT / "frappe_app")
    }
    assert len(versions) == 1, versions
    assert _metadata(guard)["Name"] == "scion-erp-guard"
