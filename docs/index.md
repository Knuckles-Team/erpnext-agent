# ERPNext

Connects to ERPNext: list employees, leads and salary slips, check leave balances, create payroll entries, and approve leave applications.

**Ask your agent**

- How many employees work in the sales department?
- What leave balance is left for each employee?
- Are the salary slips ready for this month?

**Use it through Arbora.** Connect your assistant once with `arbora plugin install --harness <your harness>`,
then ask in plain words, or look for its tools with `find(intent="ERPNext tools")`. [How to use Arbora](/use/).

**Install it on its own**

```
pip install erpnext-agent
```

**What needs your approval.** Anything that changes data asks first, for example `erpnext_add_employee_checkin`, `erpnext_add_holiday_list_weekly_offs`, `erpnext_allocate_leave`, `erpnext_amend_document`.

## Overview

`erpnext-agent` wraps the ERPNext / Frappe Framework REST and whitelisted-RPC
surface with typed, deterministic MCP tools, and ships an optional Pydantic-AI

- **`Api`** — a tolerant `requests`-based REST/RPC facade over the Frappe site
  (token or username/password authentication, configurable TLS verification).
- **Document and method tools** — read, create, update, delete, and list any
  ERPNext DocType, plus `call_method` to invoke any whitelisted RPC endpoint
  (covering custom server functions).
  (`erpnext-agent`) that calls those tools through a policy router.

The connector remains inactive when credentials are absent, so it is safe to load
in any environment.

## Explore the documentation

<div class="grid cards" markdown>

- :material-rocket-start: **[Installation](installation.md)** — pip, source, extras, and the prebuilt Docker image.
- :material-console: **[Usage](usage.md)** — the MCP tools, the `Api` client, and example prompts.
- :material-database-cog: **[Backing Platform](platform.md)** — deploy ERPNext / Frappe with Docker.
- :material-sitemap: **[Overview](overview.md)** — the dynamic facade and FastMCP tool layer.
- :material-tag-multiple: **[Concepts](concepts.md)** — the `CONCEPT:ERPN-*` registry.

</div>

## Quick start

```bash
pip install "erpnext-agent[mcp]"
erpnext-mcp                       # stdio MCP server (default transport)
```

Connect it to an ERPNext / Frappe site:

```bash
export ERPNEXT_URL=<configured-endpoint>
export ERPNEXT_TOKEN=<runtime-secret>
erpnext-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

See **[Installation](installation.md)** and **[Deployment](deployment.md)** for the
full matrix (PyPI extras, Docker image, all transports, reverse proxy, DNS).

## Spec delivery

[Spec delivery dashboard](spec-delivery/). No owned specs are recorded yet.
Missing requirement and code mappings remain unknown.
