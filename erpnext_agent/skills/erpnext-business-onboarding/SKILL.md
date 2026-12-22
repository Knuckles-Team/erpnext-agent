---
name: erpnext-business-onboarding
skill_type: skill
description: >-
  Onboard a business into ERPNext (Frappe) via erpnext-mcp, repeatably: collect inputs, validate on the server, show a dry-run plan, apply only after approval, then verify. Re-running changes nothing. Use to set up a new or extra company, or to check that a company's set-up is complete.
license: MIT
tags: [erpnext, frappe, onboarding, company, setup-wizard, idempotent, mcp]
metadata:
  version: '1.0.0'
---
# ERPNext business onboarding

Scope: Onboard a business into ERPNext (Frappe) through the erpnext-mcp MCP server, repeatably and idempotently: collect the inputs (legal name, abbreviation, country, currency, fiscal year, time zone, chart of accounts, tax ID, address, bank, holiday list, departments, designations, CRM stages), validate them on the server, show a dry-run plan of what exists and what will be created, apply only after approval (setup wizard on a fresh site, otherwise company-level records), then verify. Re-running changes nothing. Use when the agent must set up a new or extra company, or check that a company's set-up is complete.

Collect → validate → dry run → approve → apply → verify. One input document
drives every step: [the onboarding spec](references/onboarding-spec.yaml).

## Steps

1. Check the site with `erpnext_get_setup_status` and verify it states whether the setup wizard is complete and which companies exist.
2. Pick valid choices with `erpnext_list_chart_of_accounts_templates` and verify the chosen template is returned for the country.
3. Dry-run the spec with `erpnext_plan_business_onboarding` and verify `valid` is true with an empty `errors` list. Keep its `digest`.
4. After the owner approves the plan, call `erpnext_apply_business_onboarding` with the same spec, `approved_plan` set to that `digest` and `confirm` true, and verify the result lists `applied` steps and no `missing`.
5. Check the outcome with `erpnext_verify_business_onboarding` and verify `verified` is true.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| A tool answers `approval_required`, or `cancelled` with a request to confirm | The tool changes ERPNext, and the call lacks the approval of the host or `confirm=true` | Show the person the exact call, get the approval, then repeat that one call with `confirm=true` |
| `valid` is false | An input is unknown or missing, for example country, currency, time zone or chart template | Fix each item listed in `errors`, using `erpnext_list_timezones` or `erpnext_search_link` for valid values, and plan again |
| `PLAN_CHANGED` | The spec, the site or its records differ from the approved plan | Run `erpnext_plan_business_onboarding` again, show the new plan to the owner, and apply with its `digest` after approval |
| Verify reports `missing` steps | A record was not created or differs from the spec | Correct the matching section of the spec, plan again and apply the new plan after approval; it holds only the pending steps |
| Wizard would run on a live site | `mode` is `auto` on a fresh site | Set `mode` to `company` for an extra or test company, and run the wizard only with the owner's legal details |

## 1. Collect
Fill the spec with the owner. Required: `company.name`, `company.abbr`,
`company.country`, `company.currency`, `company.chart_of_accounts`,
`fiscal_year.start_date`, `fiscal_year.end_date`, `time_zone`. Optional:
`company.tax_id`, `address`, `bank`, `hr` (holiday list, departments,
designations), `crm` (sales stages, opportunity types), `admin` (wizard only).
Help the owner pick valid values:
- time zones: `erpnext_list_timezones`;
- chart templates for the country: `erpnext_list_chart_of_accounts_templates`;
- countries and currencies: `erpnext_search_link` `Country` / `Currency`.

## 2. Validate and dry run
`erpnext_get_setup_status` shows whether the site's setup wizard is complete and
which companies exist. Then `erpnext_plan_business_onboarding` with the spec:
- `valid` false lists every input problem in `errors` (unknown country,
  currency, time zone or chart template; missing fields; an existing company
  with another abbreviation). Fix and re-plan.
- `steps` lists every record with `status` `exists`, `create` or `update`, and
  `mode`: `setup_wizard` (fresh site, spec `mode` `auto`) or `company`.
Show the plan to the owner and stop for approval.

## 3. Apply (approved only)
`erpnext_apply_business_onboarding` with the same spec, `approved_plan` set to the
`digest` of the approved plan, and `confirm` true. It plans again and refuses with
`PLAN_CHANGED` when anything differs, so it applies only what the owner saw. It
creates or updates only the pending steps, in order: setup wizard or company,
fiscal year, tax ID, address, bank, bank ledger and bank account, holiday list
(and the company default), departments, designations, sales stages, opportunity
types. It returns `applied`, then `verified` and `missing`.
- To run the wizard alone, call `erpnext_complete_setup_wizard` with the values of the
  `setup_wizard` step and `approved_plan` set to the `digest` of that step. Either way
  it is site-wide and one-time. Only run it with the owner's approval of the
  real legal details; for an extra or test company set `mode` `company`.

## 4. Verify and re-run
`erpnext_verify_business_onboarding` must report `verified` true with no
`missing` steps. Running the plan again shows every step as `exists`; running
applying that plan writes nothing.

## Single records (outside a full onboarding)
`erpnext_create_company`, `erpnext_create_fiscal_year`, `erpnext_create_address`,
`erpnext_create_bank`, `erpnext_create_bank_account`, `erpnext_set_tax_id`,
`erpnext_create_holiday_list`, `erpnext_create_department`,
`erpnext_create_designation`, `erpnext_create_sales_stage`,
`erpnext_create_opportunity_type`.

## Guardrails
- Dry run first, every time. Apply only after approval of that plan.
- Never complete the real site's setup wizard without the owner's legal details
  and explicit approval. Test companies are named `zz-validation-<date>` and are
  removed afterwards (`erpnext_delete_document`, newest records first).
- Never invent tax IDs or bank numbers; leave them out until the owner gives them.
