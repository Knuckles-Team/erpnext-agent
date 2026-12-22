# CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `erpnext-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `erpnext_agent` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 2 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
pyproject.toml  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

The rows are delivered in place; the design is the caller chain below.

### Lifecycle ontology (CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009)

`erpnext_agent/ontology/lifecycle.ttl` describes the machine of `CONN-ERPNEXT-AGENT-R011`. It declares one machine class, three state classes, four transition classes, event and guard classes, and the refusal reasons. Every class extends a medulla core state-machine class; the file never imports the core ontology. The test compares the file with the code table, so a state added in code without an ontology class fails the build.

### The tax records of the billing system (CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R030)

- **Owner:** this connector; the change sits in the served document surface of `erpnext_agent`.
- **Cohesion:** the tax document types use the present list and amend tools; no new module.
- **Dependency direction:** The tools call the client methods, and the client calls the SDK transport. Nothing imports another connector.
- **Interface depth:** 1 row on a present surface; no new tool.
- **Special cases:** None beyond the typed refusals of the row.
- **State:** None. The upstream system holds every record.
- **Environment:** Offline tests with recorded answers.

### Amendments

- 2026-11-06: HR, CRM and onboarding content. Five workflow skills join `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R003` (lead nurturing, hire to retire, leave approval, payroll run, business onboarding with its input schema); role prompts get `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R008`; the ontology adds HR, CRM and onboarding classes under `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R005` to `R007`, and leads and opportunities become rank 1 (ERPNext is the CRM of record).
- 2026-11-06: document lifecycle in the ontology (organization constitution Article XXXI). Row `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009` and its children R009.1 to R009.3 describe the machine of `CONN-ERPNEXT-AGENT-R011` and extend `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R005` to `R007`.
- 2026-11-07: surface backfill. Row `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R010` adds the tool-use contracts, agent-definition prompts and the session skill the connector-standard surface gate requires, and raises the SDK floor to 0.9.1.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001`: the erpnext-mcp console script (scion_sdk.cli:serve) loads the scion_sdk.connector entry point erpnext_agent:connector (erpnext_agent/__init__.py:89), and the SDK build_server serves the packaged skills, ontology and prompts as resources and prompts.
2. `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002`: `erpnext_agent/connector_sources.py` `SCHEMA_MAPPINGS` maps the Supplier, Item, PurchaseOrder and Customer doctypes to the medulla core classes Supplier, SupplyChainItem, PurchaseOrder and Customer; the consumer is MEDULLA-CQ-XSRC-R002.7.
3. `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R008`: the `scion_sdk.prompt_providers` entry point (`erpnext-agent = erpnext_agent.prompts`) serves each JSON prompt under erpnext_agent/prompts/ as an MCP prompt whose text is `instructions.core_directive` (scion_sdk.mcp._content_prompts); erpnext_agent/ontology/surface.ttl links the prompt to its skills and tools by feature.
4. `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009`: the `scion_sdk.ontology_providers` entry point federates erpnext_agent/ontology/lifecycle.ttl with the other ontology files; the same entry point serves surface.ttl, and the SDK serves the amended skills and the `erp_operator` prompt.

## Cross-repo seams

- Seam: the tax records of the billing system: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R030`. Contract: [tax-facts-from-the-billing-venue.md](contracts/tax-facts-from-the-billing-venue.md).

The other cited owner rows are library capabilities the connector calls in process; spec.md names them.
