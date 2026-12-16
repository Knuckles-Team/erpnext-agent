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

## Cross-connector use cases

The onboarding video family follows the fleet's shared video pattern: every connector commits its own narration source and digest record, the explainer-video production skill renders it offline, and the hosting rule owned in pipelines publishes it as a release asset. The competency questions below answer the family's own surface; no cross-connector join enters the source.

### CQ-1 What does the connector video state?

- Join keys: none — the narration source joins no ontology classes; the scene content digest is the family's only identity.
- OWL: none — the family declares no properties and enters no vocabulary; the words are prose, not triples.
- SHACL: none — no shapes are declared; the bound test holds the JSON shape and the sentence ceilings instead.
- UQL: none — no graph queries exist; the surface is the README embed and the release asset.
- Source: `docs/video/script.json` — one sentence per beat; every sentence echoes a beat of this repository's README and the bound test proves the grounding.

### CQ-2 Where does the video publish and who hosts it?

- Join keys: none — publication joins no classes; the release asset URL is the stable identity.
- OWL: none — the hosting rule declares no ontology; it is a publication policy.
- SHACL: none — the release procedure gates the assets, not a graph; the bound test holds the embed vectors.
- UQL: none — no graph queries exist; consumers read the README link.
- Hosting rule: pipelines' video hosting rule (cited in prose above) — the video publishes as a release asset of the dedicated immutable `video-<version>` release; the Pages deploy carries zero video bytes.

### CQ-3 When does the video re-render?

- Join keys: none — the re-render rule keys on the scene content digest alone.
- OWL: none — the digest is a hash of the committed JSON, not an ontology record.
- SHACL: none — the digest check in the bound test is the only shape the record holds.
- UQL: none — no graph queries exist; the suite reads the record directly.
- Digest: the scene content digest recorded in `docs/video/digest.json` is the SHA-256 of the canonical JSON of the two scene sources, hashed in name order.

Cross-repo ID: PIPE-PAGES-R071 (pipelines' video hosting rule — the release-asset publication of CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R014; it resolves against pipelines' main when its hosting PR merges).
