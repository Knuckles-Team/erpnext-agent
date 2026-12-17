"""What ERPNext provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)

from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Read and change ERPNext records: customers, leads and opportunities, employees, leave and "
        "attendance, payroll, and any other document type, with cancels and deletes refused until you confirm."
    ),
    asks=(
        "Which leads are still unqualified, and which opportunities are at the Proposal stage?",
        "How many leave days does employee HR-EMP-00012 have left, and apply two days of annual leave from Monday for her.",
        "Run the Accounts Receivable report for my company and show me the biggest overdue invoices.",
    ),
    example=ProfileExample(
        tool="erpnext_list_documents",
        arguments={"doctype": "Customer"},
        text="Lists customers with their names; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Documents",
            can_do="Create, read, list, update, rename, submit, cancel, amend and delete any document of any type, and run its methods.",
            tools=("erpnext_*_document", "erpnext_list_documents", "erpnext_run_document_method"),
        ),
        ProfilePurpose(
            purpose="Lookups and reports",
            can_do="Count documents, read or set one field, search by name, describe a document type, run reports, upload files and call whitelisted methods.",
            tools=(
                "erpnext_get_count",
                "erpnext_get_doctype_meta",
                "erpnext_get_value",
                "erpnext_set_value",
                "erpnext_search_link",
                "erpnext_run_report",
                "erpnext_upload_file",
                "erpnext_call_method",
            ),
        ),
        ProfilePurpose(
            purpose="Sales pipeline",
            can_do="Capture and qualify leads, raise and move opportunities, convert them to customers, and schedule follow-ups and log calls.",
            tools=(
                "erpnext_create_lead",
                "erpnext_update_lead",
                "erpnext_qualify_lead",
                "erpnext_list_leads",
                "erpnext_create_opportunity_from_lead",
                "erpnext_create_opportunity_lost_reason",
                "erpnext_create_opportunity_type",
                "erpnext_declare_opportunity_lost",
                "erpnext_list_opportunities",
                "erpnext_list_opportunity_types",
                "erpnext_update_opportunity_stage",
                "erpnext_create_sales_stage",
                "erpnext_list_sales_stages",
                "erpnext_make_customer_from_lead",
                "erpnext_make_customer_from_opportunity",
                "erpnext_create_follow_up",
                "erpnext_close_follow_up",
                "erpnext_list_follow_ups",
                "erpnext_log_communication",
            ),
        ),
        ProfilePurpose(
            purpose="Employees",
            can_do="Hire, update and relieve employees, and manage departments and designations.",
            tools=(
                "erpnext_create_employee",
                "erpnext_get_employee",
                "erpnext_list_employees",
                "erpnext_update_employee",
                "erpnext_relieve_employee",
                "erpnext_create_department",
                "erpnext_list_departments",
                "erpnext_create_designation",
                "erpnext_list_designations",
            ),
        ),
        ProfilePurpose(
            purpose="Leave and attendance",
            can_do="Apply for, approve and reject leave, check balances, allocate leave, keep holiday lists, and record check-ins and attendance.",
            tools=(
                "erpnext_add_employee_checkin",
                "erpnext_add_holiday_list_weekly_offs",
                "erpnext_allocate_leave",
                "erpnext_apply_leave",
                "erpnext_approve_leave_application",
                "erpnext_reject_leave_application",
                "erpnext_create_holiday_list",
                "erpnext_create_leave_type",
                "erpnext_get_holiday_list",
                "erpnext_get_leave_balance",
                "erpnext_list_attendance",
                "erpnext_mark_attendance",
                "erpnext_mark_bulk_attendance",
            ),
        ),
        ProfilePurpose(
            purpose="Payroll",
            can_do="Define salary components and structures, assign them to employees, and create, fill and submit payroll entries and salary slips.",
            tools=(
                "erpnext_assign_salary_structure",
                "erpnext_create_payroll_entry",
                "erpnext_create_salary_component",
                "erpnext_create_salary_slips",
                "erpnext_create_salary_structure",
                "erpnext_fill_payroll_employees",
                "erpnext_get_salary_slip",
                "erpnext_list_salary_slips",
                "erpnext_submit_salary_slips",
            ),
        ),
        ProfilePurpose(
            purpose="Company setup",
            can_do="Run the setup wizard, plan and apply a business onboarding, and create companies, fiscal years, banks, addresses and tax ids.",
            tools=(
                "erpnext_apply_business_onboarding",
                "erpnext_plan_business_onboarding",
                "erpnext_verify_business_onboarding",
                "erpnext_complete_setup_wizard",
                "erpnext_get_setup_status",
                "erpnext_create_address",
                "erpnext_create_bank",
                "erpnext_create_bank_account",
                "erpnext_create_company",
                "erpnext_create_fiscal_year",
                "erpnext_list_chart_of_accounts_templates",
                "erpnext_list_timezones",
                "erpnext_set_tax_id",
            ),
        ),
        ProfilePurpose(
            purpose="Session and server",
            can_do="Log in and out, show the signed-in user and read the installed app versions.",
            tools=("erpnext_login", "erpnext_logout", "erpnext_get_logged_user", "erpnext_get_version"),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load the records of an ERPNext document type into the knowledge graph.",
            tools=("erpnext_ingest",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="ERPNEXT_URL",
            required=True,
            meaning="Base URL of your ERPNext site.",
            example="https://erp.example.com",
        ),
        ProfileSetting(
            name="ERPNEXT_TOKEN",
            required=False,
            meaning="API key and secret of an ERPNext user, as key:secret; use this or a username and password.",
            example="your-api-key:your-api-secret",
        ),
        ProfileSetting(
            name="ERPNEXT_AGENT_USERNAME",
            required=False,
            meaning="User name to sign in with when no token is set.",
            example="agent@example.com",
        ),
        ProfileSetting(
            name="ERPNEXT_AGENT_PASSWORD",
            required=False,
            meaning="Password for that user.",
            example="your-password",
        ),
        ProfileSetting(
            name="ERPNEXT_ROUTE_HOST",
            required=False,
            meaning="Site name to send as the host header when several sites share one address.",
            example="erp.example.com",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="ERPNext",
    dashboard=DashboardCard(widget_type="erpnext", name="ERPNext", category="Business", icon="building-2", env_prefix="ERPNEXT"),
    profile=PROFILE,
)
