"""Business onboarding: validate, dry-run plan, apply once, verify, re-run changes nothing."""

import asyncio
import copy
from unittest.mock import patch

import pytest
from fake_frappe import FakeFrappe
from fastmcp import Client
from scion_sdk.connector import build_server
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.call_context import APPROVAL_META_KEY

from erpnext_agent.api_client import Api

SPEC = {
    "mode": "company",
    "company": {
        "name": "zz-validation-co",
        "abbr": "ZZV",
        "country": "United States",
        "currency": "USD",
        "chart_of_accounts": "Standard",
        "tax_id": "00-0000000",
    },
    "fiscal_year": {"start_date": "2026-01-01", "end_date": "2026-12-31"},
    "time_zone": "America/Chicago",
    "address": {
        "title": "zz-validation-co",
        "address_line1": "1 Test Way",
        "city": "Testville",
    },
    "bank": {"bank_name": "zz-validation-bank", "account_name": "Operating"},
    "hr": {
        "holiday_list": {
            "name": "zz-validation-holidays",
            "from_date": "2026-01-01",
            "to_date": "2026-01-31",
            "weekly_off": "Sunday",
            "holidays": [{"date": "2026-01-01", "description": "New Year"}],
        },
        "departments": ["Operations"],
        "designations": ["zz-validation-engineer"],
    },
    "crm": {"sales_stages": ["zz-validation-stage"], "opportunity_types": ["zz-type"]},
}


def _client(server: FakeFrappe) -> Api:
    client = Api(base_url="http://localhost")
    patch.object(client, "request", side_effect=server.request).start()
    return client


def _apply(client: Api, spec: dict) -> dict:
    """Plan, then apply exactly that plan."""
    digest = client.plan_business_onboarding(spec)["digest"]
    return client.apply_business_onboarding(spec, approved_plan=digest)


def _call(tool: str, arguments: dict) -> dict:
    """One approved call of a served tool; ``confirm`` is left to the arguments."""

    async def run():
        async with Client(build_server("erpnext_agent", command_args=[])[1]) as client:
            return await client.call_tool(
                tool, arguments, meta={APPROVAL_META_KEY: "approval:1"}
            )

    return asyncio.run(run()).structured_content


@pytest.fixture(autouse=True)
def _stop_patches():
    yield
    patch.stopall()


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R010")
def test_plan_validates_inputs_against_the_server():
    client = _client(FakeFrappe())
    bad = copy.deepcopy(SPEC)
    bad["company"].update(country="Atlantis", currency="XXX", chart_of_accounts="X")
    bad["time_zone"] = "Mars/Olympus"
    plan = client.plan_business_onboarding(bad)
    assert plan["valid"] is False
    assert plan["steps"] == []
    joined = " ".join(plan["errors"])
    for word in ("Atlantis", "XXX", "Mars/Olympus", "'X'"):
        assert word in joined
    missing = client.plan_business_onboarding({"company": {"name": "a"}})
    assert "missing input: company.abbr" in missing["errors"]
    assert "missing input: time_zone" in missing["errors"]


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R010")
def test_dry_run_writes_nothing_and_lists_every_record():
    server = FakeFrappe()
    client = _client(server)
    plan = client.plan_business_onboarding(SPEC)
    assert plan["valid"] and plan["mode"] == "company"
    assert server.writes == []
    statuses = {(s["step"], s["name"]): s["status"] for s in plan["steps"]}
    assert statuses[("company", "zz-validation-co")] == "create"
    assert statuses[("department", "Operations - ZZV")] == "create"
    assert statuses[("bank_ledger", "Operating - ZZV")] == "create"
    assert plan["pending"] == len(plan["steps"])
    with patch.object(Api, "request", side_effect=server.request):
        unconfirmed = _call(
            "erpnext_apply_business_onboarding",
            {"spec": SPEC, "approved_plan": plan["digest"]},
        )
    assert unconfirmed["cancelled"] is True and server.writes == []


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R010")
def test_apply_creates_once_verifies_and_rerun_is_a_no_op():
    server = FakeFrappe()
    client = _client(server)
    first = _apply(client, SPEC)
    assert first["verified"] is True, first["missing"]
    created = {w[1] for w in server.writes if w[0] == "create"}
    assert {
        "Company/zz-validation-co",
        "Fiscal Year/2026",
        "Address/zz-validation-co-Billing",
        "Bank/zz-validation-bank",
        "Account/Operating - ZZV",
        "Bank Account/Operating - zz-validation-bank",
        "Holiday List/zz-validation-holidays",
        "Department/Operations - ZZV",
        "Designation/zz-validation-engineer",
        "Sales Stage/zz-validation-stage",
        "Opportunity Type/zz-type",
    } <= created
    company = server.db["Company"]["zz-validation-co"]
    assert company["default_holiday_list"] == "zz-validation-holidays"
    holidays = server.db["Holiday List"]["zz-validation-holidays"]["holidays"]
    assert len(holidays) == 5  # New Year plus four Sundays of January 2026
    writes = len(server.writes)
    again = _apply(client, SPEC)
    assert again["applied"] == [] and again["verified"] is True
    assert len(server.writes) == writes
    replan = client.plan_business_onboarding(SPEC)
    assert replan["pending"] == 0
    assert {s["status"] for s in replan["steps"]} == {"exists"}


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R010")
def test_changed_tax_id_and_unlinked_fiscal_year_are_updates():
    server = FakeFrappe()
    client = _client(server)
    _apply(client, SPEC)
    server.db["Fiscal Year"]["2026"]["companies"] = [{"company": "Other Co"}]
    changed = copy.deepcopy(SPEC)
    changed["company"]["tax_id"] = "11-1111111"
    plan = client.plan_business_onboarding(changed)
    updates = {s["step"]: s for s in plan["steps"] if s["status"] == "update"}
    assert set(updates) == {"tax_id", "fiscal_year"}
    assert updates["fiscal_year"]["payload"]["companies"][-1] == {
        "company": "zz-validation-co"
    }
    result = _apply(client, changed)
    assert result["verified"] is True
    assert server.db["Company"]["zz-validation-co"]["tax_id"] == "11-1111111"


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R010")
def test_incomplete_wizard_runs_setup_complete_only_when_planned():
    server = FakeFrappe(setup_complete=False)
    client = _client(server)
    auto = dict(SPEC, mode="auto")
    plan = client.plan_business_onboarding(auto)
    assert plan["mode"] == "setup_wizard" and plan["setup_complete"] is False
    assert plan["steps"][0]["step"] == "setup_wizard"
    assert plan["steps"][0]["payload"]["company_abbr"] == "ZZV"
    # Company mode never calls the wizard, even when it is not complete.
    company_mode = client.plan_business_onboarding(SPEC)
    assert all(s["step"] != "setup_wizard" for s in company_mode["steps"])
    result = _apply(client, auto)
    assert server.wizard_args["company_name"] == "zz-validation-co"
    assert server.wizard_args["setup_demo"] == 0
    assert result["verified"] is True
    assert client.get_setup_status()["setup_complete"] is True


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R010")
def test_setup_wizard_tool_refuses_without_confirm(monkeypatch):
    server = FakeFrappe(setup_complete=False)
    monkeypatch.setenv("ERPNEXT_URL", "http://localhost")
    monkeypatch.setenv("AUTH_TYPE", "none")
    monkeypatch.setattr(Api, "request", lambda self, *a, **k: server.request(*a, **k))
    step = _client(server).plan_business_onboarding(dict(SPEC, mode="auto"))["steps"][0]
    arguments = {
        name: value
        for name, value in step["payload"].items()
        if name not in ("setup_demo", "enable_telemetry")
    }
    arguments["approved_plan"] = step["digest"]
    refused = _call("erpnext_complete_setup_wizard", arguments)
    assert refused["cancelled"] is True and server.wizard_args is None
    _call("erpnext_complete_setup_wizard", {**arguments, "confirm": True})
    assert server.wizard_args["company_abbr"] == "ZZV"
    assert server.wizard_args["timezone"] == SPEC["time_zone"]


WIZARD = (
    "zz-validation-co",
    "ZZV",
    "United States",
    "USD",
    "UTC",
    "2026-01-01",
    "2026-12-31",
    "Standard",
)


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R019")
def test_a_call_that_names_no_approved_plan_fails():
    server = FakeFrappe(setup_complete=False)
    client = _client(server)
    with pytest.raises(TypeError, match="approved_plan"):
        client.apply_business_onboarding(SPEC)
    with pytest.raises(TypeError, match="approved_plan"):
        client.complete_setup_wizard(*WIZARD)
    assert server.writes == [] and server.wizard_args is None


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R019")
@pytest.mark.parametrize("change", ["spec", "record", "site", "host", "invented"])
def test_apply_refuses_a_plan_that_is_not_the_current_one(change):
    server = FakeFrappe()
    client = _client(server)
    digest = client.plan_business_onboarding(SPEC)["digest"]
    spec = copy.deepcopy(SPEC)
    if change == "spec":
        spec["company"]["tax_id"] = "99-9999999"
    elif change == "record":
        server.db["Bank"] = {"zz-validation-bank": {"name": "zz-validation-bank"}}
    elif change == "site":
        client.base_url = "http://other"
    elif change == "host":
        client.route_host = "other"
    else:
        digest = "yes"
    with pytest.raises(RefusalError, match="not the digest of the current plan"):
        client.apply_business_onboarding(spec, approved_plan=digest)
    assert server.writes == []


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R019")
def test_the_wizard_runs_only_with_the_digest_of_its_planned_step():
    server = FakeFrappe(setup_complete=False)
    client = _client(server)
    plan = client.plan_business_onboarding(dict(SPEC, mode="auto"))
    step = plan["steps"][0]
    values = {
        name: value
        for name, value in step["payload"].items()
        if name not in ("setup_demo", "enable_telemetry")
    }
    for bad, digest in (
        ({**values, "company_abbr": "OTHER"}, step["digest"]),
        (values, plan["digest"]),
    ):
        with pytest.raises(RefusalError, match="not the digest of the current plan"):
            client.complete_setup_wizard(**bad, approved_plan=digest)
    assert server.wizard_args is None
    client.complete_setup_wizard(**values, approved_plan=step["digest"])
    assert server.wizard_args["company_name"] == "zz-validation-co"
    server.wizard_args = None
    with pytest.raises(RefusalError, match="already complete"):
        client.complete_setup_wizard(**values, approved_plan=step["digest"])
    assert server.wizard_args is None


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R010")
def test_empty_app_table_falls_back_to_the_system_settings_flag():
    server = FakeFrappe(setup_complete=False)
    server.db["Installed Applications"]["Installed Applications"][
        "installed_applications"
    ] = []
    client = _client(server)
    assert client.get_setup_status()["setup_complete"] is False
    server.system_setup_complete = True
    assert client.get_setup_status()["setup_complete"] is True
