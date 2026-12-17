# ERPNext

[Pages](https://knuckles-team.github.io/erpnext-agent/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=erpnext-agent) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/erpnext-agent)](https://pypi.org/project/erpnext-agent/) [![License](https://img.shields.io/pypi/l/erpnext-agent)](LICENSE) [![CI](https://github.com/Knuckles-Team/erpnext-agent/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/erpnext-agent/actions/workflows/connector.yml)

Read and change ERPNext records: customers, leads and opportunities, employees, leave and attendance, payroll, and any other document type, with cancels and deletes refused until you confirm.

## What you can ask

- Which leads are still unqualified, and which opportunities are at the Proposal stage?
- How many leave days does employee HR-EMP-00012 have left, and apply two days of annual leave from Monday for her.
- Run the Accounts Receivable report for my company and show me the biggest overdue invoices.

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="ERPNext tools")`. Arbora serves this connector as the fleet server `erpnext-agent`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `erpnext-agent`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install erpnext-agent
ERPNEXT_URL=https://erp.example.com erpnext-agent --transport stdio
```

## Example

Lists customers with their names; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "erpnext-agent",
        "tool": "erpnext_list_documents",
        "arguments": {"doctype": "Customer"},
    },
)
```

## Tools by purpose

87 tools; 29 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Documents | Create, read, list, update, rename, submit, cancel, amend and delete any document of any type, and run its methods. | `erpnext_amend_document`, `erpnext_cancel_document`, `erpnext_create_document`, `erpnext_delete_document`, `erpnext_make_mapped_document`, `erpnext_rename_document`, `erpnext_run_document_method`, `erpnext_submit_document`, `erpnext_update_document` |
| Lookups and reports | Count documents, read or set one field, search by name, describe a document type, run reports, upload files and call whitelisted methods. | `erpnext_call_method`, `erpnext_set_value`, `erpnext_upload_file` |
| Sales pipeline | Capture and qualify leads, raise and move opportunities, convert them to customers, and schedule follow-ups and log calls. | `erpnext_close_follow_up`, `erpnext_create_follow_up`, `erpnext_create_lead`, `erpnext_create_opportunity_from_lead`, `erpnext_create_opportunity_lost_reason`, `erpnext_create_opportunity_type`, `erpnext_create_sales_stage`, `erpnext_declare_opportunity_lost`, `erpnext_log_communication`, `erpnext_make_customer_from_lead`, `erpnext_make_customer_from_opportunity`, `erpnext_qualify_lead`, `erpnext_update_lead`, `erpnext_update_opportunity_stage` |
| Employees | Hire, update and relieve employees, and manage departments and designations. | `erpnext_create_department`, `erpnext_create_designation`, `erpnext_create_employee`, `erpnext_relieve_employee`, `erpnext_update_employee` |
| Leave and attendance | Apply for, approve and reject leave, check balances, allocate leave, keep holiday lists, and record check-ins and attendance. | `erpnext_add_employee_checkin`, `erpnext_add_holiday_list_weekly_offs`, `erpnext_allocate_leave`, `erpnext_apply_leave`, `erpnext_approve_leave_application`, `erpnext_create_holiday_list`, `erpnext_create_leave_type`, `erpnext_mark_attendance`, `erpnext_mark_bulk_attendance`, `erpnext_reject_leave_application` |
| Payroll | Define salary components and structures, assign them to employees, and create, fill and submit payroll entries and salary slips. | `erpnext_assign_salary_structure`, `erpnext_create_payroll_entry`, `erpnext_create_salary_component`, `erpnext_create_salary_slips`, `erpnext_create_salary_structure`, `erpnext_fill_payroll_employees`, `erpnext_submit_salary_slips` |
| Company setup | Run the setup wizard, plan and apply a business onboarding, and create companies, fiscal years, banks, addresses and tax ids. | `erpnext_apply_business_onboarding`, `erpnext_complete_setup_wizard`, `erpnext_create_address`, `erpnext_create_bank`, `erpnext_create_bank_account`, `erpnext_create_company`, `erpnext_create_fiscal_year`, `erpnext_set_tax_id` |
| Session and server | Log in and out, show the signed-in user and read the installed app versions. | `erpnext_login` |
| Knowledge graph | Load the records of an ERPNext document type into the knowledge graph. | `erpnext_ingest` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `ERPNEXT_URL` | yes | Base URL of your ERPNext site. |
| `ERPNEXT_TOKEN` | no | API key and secret of an ERPNext user, as key:secret; use this or a username and password. |
| `ERPNEXT_AGENT_USERNAME` | no | User name to sign in with when no token is set. |
| `ERPNEXT_AGENT_PASSWORD` | no | Password for that user. |
| `ERPNEXT_ROUTE_HOST` | no | Site name to send as the host header when several sites share one address. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
