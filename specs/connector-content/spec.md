# CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.business.erpnext-agent — erpnext-agent

Owner: erpnext-agent. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `erpnext-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `erpnext-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002` (resolve the ontology classes for supplier, item, purchase order and customer) is exercised, **Then** resolve the ontology classes for supplier, item, purchase order and customer.
3. **Given** the connector is configured, **When** the behaviour of row `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R011` (pack extends only the core ontology) is exercised, **Then** no core class or property is redeclared and no retired IRI base remains. Test: `tests/test_pack_extends_core.py::test_pack_declares_no_core_term`.

### Edge Cases

- If `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002` is not met, its proving test fails: resolve the ontology classes for supplier, item, purchase order and customer.
- If `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R011` is not met, its proving test fails: pack extends only the core ontology.

## Requirements

- **FR-001**: Default content. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001`.
- **FR-002**: Resolve the ontology classes for supplier, item, purchase order and customer. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002`.
- **FR-003**: Proven business workflows ship as served skills. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R003`.
- **FR-004**: The operator prompt names the served tools and the workflow skills. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R004`.
- **FR-005**: Every ontology class rolls up to medulla core by subclassing. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R005`.
- **FR-006**: The ontology records the served surface and its links. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R006`.
- **FR-007**: The ontology locates each class's data and how medulla federates it. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R007`.
- **FR-008**: Each business role has a complete agent-definition prompt. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R008`.
- **FR-010**: The surface is complete. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R010`.
- **FR-009**: The document lifecycle machine is described in the ontology. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009`, `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.1`, `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.2`, `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.3`.
- **FR-011**: Pack extends only the core ontology. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R011`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001`.
- **SC-002**: Resolve the ontology classes for supplier, item, purchase order and customer. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002`.
- **SC-011**: No pack term redeclares a core term and no retired IRI base remains. Rows: `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R011`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Cross-connector use cases

The erpnext connector's served record classes join with the classes other fleet connectors serve through the identities below. Each competency question joins a class this connector serves with a declared core class the fleet's queries read.

### CQ-1 Which served supplier records do the fleet's supply-chain queries cover?

- Join keys: the venue's Supplier entity identity to the core:Supplier catalog it maps onto (the declared federation mapping), and to the items it supplies.
- OWL: the federation maps the venue entity "Supplier" onto core:Supplier (vg:authorityFor); erpx:Item rdfs:subClassOf core:SupplyChainItem.
- SHACL: every served supplier record resolves to core:Supplier through the declared federation mapping.
- UQL: SELECT ?s WHERE { ?s a core:Supplier }.

### CQ-2 Which served sales invoice records do the fleet's billing and tax queries cover?

- Join keys: the served Sales Invoice identity to the core:Document catalog it rolls up onto, and to the customer it is billed to.
- OWL: erpx:SalesInvoice rdfs:subClassOf erpx:Invoice; erpx:Invoice rdfs:subClassOf core:Document; the federation maps the venue entity "Customer" onto core:Customer.
- SHACL: every served sales invoice resolves to core:Document and its billed customer resolves to core:Customer.
- UQL: SELECT ?inv WHERE { ?inv a erpx:SalesInvoice }.

### CQ-3 Which served stock records do the fleet's inventory queries cover?

- Join keys: the served Stock Entry identity to the item it moves and the core:Document catalog it rolls up onto.
- OWL: erpx:StockEntry rdfs:subClassOf core:Document; the federation maps the venue entity "Stock Entry" onto erpx:StockEntry; erpx:Item rdfs:subClassOf core:SupplyChainItem.
- SHACL: every served stock entry names a served item that resolves to core:SupplyChainItem.
- UQL: SELECT ?se WHERE { ?se a erpx:StockEntry }.

## Overlap check

Considered: the bookkeeping connector `firefly-iii-mcp` (it holds the private accounts of a household and no business documents) and the billing records of the relationship connector `twenty-mcp` (it holds companies and opportunities and no invoices). Neither serves orders, stock and tax documents, so this connector keeps them.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R003` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R004` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |
| FR-009 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009`, `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.1`, `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.2`, `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.3` | [plan.md](plan.md) | T-009 | [test-spec.md](test-spec.md) |
| FR-010 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-012 | [test-spec.md](test-spec.md) |
| FR-011 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-013 | [test-spec.md](test-spec.md) |
