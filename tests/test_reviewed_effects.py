"""The reviewed effect of every served tool, and what a refused call sends."""

import asyncio
from unittest.mock import patch

import pytest
from fastmcp import Client
from fastmcp.tools import Tool
from mcp.shared.exceptions import MCPError
from scion_sdk.connector import build_server
from scion_sdk.mcp.call_context import APPROVAL_META_KEY

from erpnext_agent.api_client import Api
from erpnext_agent.connector_contracts import EFFECTS

#: Each entry was read in the code: a read sends only GET, ``write`` changes the
#: graph and nothing in ERPNext, and ``destructive`` changes something in ERPNext
#: or can run any method there.
REVIEWED = {
    "erpnext_add_employee_checkin": "destructive",
    "erpnext_add_holiday_list_weekly_offs": "destructive",
    "erpnext_allocate_leave": "destructive",
    "erpnext_amend_document": "destructive",
    "erpnext_apply_business_onboarding": "destructive",
    "erpnext_apply_leave": "destructive",
    "erpnext_approve_leave_application": "destructive",
    "erpnext_assign_salary_structure": "destructive",
    "erpnext_call_method": "destructive",
    "erpnext_cancel_document": "destructive",
    "erpnext_close_follow_up": "destructive",
    "erpnext_complete_setup_wizard": "destructive",
    "erpnext_create_address": "destructive",
    "erpnext_create_bank": "destructive",
    "erpnext_create_bank_account": "destructive",
    "erpnext_create_company": "destructive",
    "erpnext_create_department": "destructive",
    "erpnext_create_designation": "destructive",
    "erpnext_create_document": "destructive",
    "erpnext_create_employee": "destructive",
    "erpnext_create_fiscal_year": "destructive",
    "erpnext_create_follow_up": "destructive",
    "erpnext_create_holiday_list": "destructive",
    "erpnext_create_lead": "destructive",
    "erpnext_create_leave_type": "destructive",
    "erpnext_create_opportunity_from_lead": "destructive",
    "erpnext_create_opportunity_lost_reason": "destructive",
    "erpnext_create_opportunity_type": "destructive",
    "erpnext_create_payroll_entry": "destructive",
    "erpnext_create_salary_component": "destructive",
    "erpnext_create_salary_slips": "destructive",
    "erpnext_create_salary_structure": "destructive",
    "erpnext_create_sales_stage": "destructive",
    "erpnext_declare_opportunity_lost": "destructive",
    "erpnext_delete_document": "destructive",
    "erpnext_fill_payroll_employees": "destructive",
    "erpnext_get_count": "read",
    "erpnext_get_doctype_meta": "read",
    "erpnext_get_document": "read",
    "erpnext_get_employee": "read",
    "erpnext_get_holiday_list": "read",
    "erpnext_get_leave_balance": "read",
    "erpnext_get_logged_user": "read",
    "erpnext_get_salary_slip": "read",
    "erpnext_get_setup_status": "read",
    "erpnext_get_value": "read",
    "erpnext_get_version": "read",
    "erpnext_ingest": "write",
    "erpnext_list_attendance": "read",
    "erpnext_list_chart_of_accounts_templates": "read",
    "erpnext_list_departments": "read",
    "erpnext_list_designations": "read",
    "erpnext_list_documents": "read",
    "erpnext_list_employees": "read",
    "erpnext_list_follow_ups": "read",
    "erpnext_list_leads": "read",
    "erpnext_list_opportunities": "read",
    "erpnext_list_opportunity_types": "read",
    "erpnext_list_salary_slips": "read",
    "erpnext_list_sales_stages": "read",
    "erpnext_list_timezones": "read",
    "erpnext_log_communication": "destructive",
    "erpnext_login": "destructive",
    "erpnext_logout": "destructive",
    "erpnext_make_customer_from_lead": "destructive",
    "erpnext_make_customer_from_opportunity": "destructive",
    "erpnext_make_mapped_document": "destructive",
    "erpnext_mark_attendance": "destructive",
    "erpnext_mark_bulk_attendance": "destructive",
    "erpnext_plan_business_onboarding": "read",
    "erpnext_qualify_lead": "destructive",
    "erpnext_reject_leave_application": "destructive",
    "erpnext_relieve_employee": "destructive",
    "erpnext_rename_document": "destructive",
    "erpnext_run_document_method": "destructive",
    "erpnext_run_report": "read",
    "erpnext_search_link": "read",
    "erpnext_set_tax_id": "destructive",
    "erpnext_set_value": "destructive",
    "erpnext_submit_document": "destructive",
    "erpnext_submit_salary_slips": "destructive",
    "erpnext_update_document": "destructive",
    "erpnext_update_employee": "destructive",
    "erpnext_update_lead": "destructive",
    "erpnext_update_opportunity_stage": "destructive",
    "erpnext_upload_file": "destructive",
    "erpnext_verify_business_onboarding": "read",
}
HINTS = {"read": (True, False), "write": (False, False), "destructive": (False, True)}
DESTRUCTIVE = sorted(name for name, effect in REVIEWED.items() if effect[0] == "d")
SAMPLES = {"string": "x", "object": {}, "array": [], "integer": 1, "number": 1}


@pytest.fixture(scope="module")
def server():
    return build_server("erpnext_agent", command_args=[])[1]


@pytest.fixture(scope="module")
def tools(server) -> dict[str, Tool]:
    return {tool.name: tool for tool in asyncio.run(server.list_tools())}


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R018")
def test_every_served_tool_has_its_reviewed_effect(tools) -> None:
    """A new, renamed or changed tool fails here until somebody has read its code."""
    hints = {
        name: (tool.annotations.read_only_hint, tool.annotations.destructive_hint)
        for name, tool in tools.items()
    }
    assert hints == {name: HINTS[effect] for name, effect in REVIEWED.items()}
    assert {name: REVIEWED[name] for name in EFFECTS} == EFFECTS
    asks = {
        name
        for name, tool in tools.items()
        if "confirm" in tool.parameters["properties"]
    }
    assert asks == set(DESTRUCTIVE)


def _required(tool: Tool) -> dict:
    """A value for each required argument, so that only the refusal stops the call."""
    properties = tool.parameters["properties"]
    return {
        name: SAMPLES.get(properties[name].get("type"), "x")
        for name in tool.parameters.get("required", [])
    }


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R018")
@pytest.mark.parametrize("name", DESTRUCTIVE)
def test_a_change_sends_nothing_without_approval_and_confirmation(
    name, server, tools
) -> None:
    arguments = _required(tools[name])

    async def run():
        async with Client(server) as client:
            for refused in (arguments, {**arguments, "confirm": True}):
                with pytest.raises(MCPError, match="approval_required"):
                    await client.call_tool(name, refused)
            return await client.call_tool(
                name, arguments, meta={APPROVAL_META_KEY: "approval:1"}
            )

    with patch.object(Api, "request") as request:
        assert asyncio.run(run()).structured_content["cancelled"] is True
    request.assert_not_called()
