"""The wheel holds the connector; the ERP server's app is another package."""

import subprocess
import sys
import tomllib
from fnmatch import fnmatchcase
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R021")
def test_the_package_search_finds_only_the_connector():
    setuptools = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"][
        "setuptools"
    ]
    search = setuptools["packages"]["find"]
    found = {
        folder.name
        for where in search["where"]
        for folder in (ROOT / where).iterdir()
        if folder.is_dir()
        and folder.name.isidentifier()
        and any(fnmatchcase(folder.name, pattern) for pattern in search["include"])
    }
    assert found == {"erpnext_agent"}
    assert set(setuptools["package-data"]) == {"erpnext_agent"}


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R021")
def test_the_connector_binds_an_invoice_without_the_app():
    script = (
        "import sys; sys.modules['scion_erp_guard'] = None\n"
        "import erpnext_agent.invoice_guard_client, erpnext_agent.invoice_writeback\n"
        "from erpnext_agent.invoice_bindings import _request\n"
        "print(_request('t', 'Company', 'key', {'company': 'Company', 'items': [{'qty': 1}]})[1])"
    )
    done = subprocess.run(
        [sys.executable, "-c", script], cwd=ROOT, capture_output=True, text=True
    )
    assert done.stdout.strip() == "Company", done.stderr


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R021")
def test_both_sides_bind_an_invoice_with_the_same_text():
    connector = ROOT / "erpnext_agent" / "invoice_bindings.py"
    app = ROOT / "frappe_app" / "scion_erp_guard" / "bindings.py"
    assert connector.read_text() == app.read_text()
