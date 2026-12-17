# CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002` | `tests/test_schema_mappings.py::test_four_doctypes_map_to_core_classes` | `SCHEMA_MAPPINGS` maps the four doctypes to the medulla core classes. |
| T-003 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R003` | `tests/test_workflow_content.py::test_workflow_skills_are_served_and_name_only_served_tools` | Each workflow skill is a served `skill://` resource and names only served tools. |
| T-004 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R004` | `tests/test_workflow_content.py::test_operator_prompt_names_served_tools_and_shipped_workflow_skills` | The prompt's tools are served and its skills are the workflow set. |
| T-005 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R005` | `tests/test_surface_ontology.py::test_every_class_rolls_up_to_core_by_subclassing_never_import` | No orphan class; no `owl:imports`. |
| T-006 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R006` | `tests/test_surface_ontology.py::test_surface_lists_exactly_the_served_tools_skills_and_prompts` | Surface tools equal served tools; every feature is realised; every tool operates on a class. |
| T-007 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R007` | `tests/test_surface_ontology.py::test_every_domain_class_has_a_live_virtual_authority` | Every record class has one virtual authority with one mapping. |
| T-008 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R008` | `tests/test_workflow_content.py::test_role_prompts_are_complete_agent_definitions` | Every role prompt names its role, goal, skills, tools, data, guardrails and outputs; its skills ship and its tools are served. |
| T-009 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.1` | `tests/test_lifecycle_ontology.py::test_lifecycle_classes_extend_core_state_machine_classes` | Machine, state and transition classes each name a core parent; no `owl:imports`. |
| T-010 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.2` | `tests/test_lifecycle_ontology.py::test_ontology_states_and_transitions_equal_the_code_machine` | The ontology state and transition sets equal the code enum and table. |
| T-011 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.3` | `tests/test_workflow_content.py::test_lifecycle_guidance_names_amend_and_every_refusal_reason` | The surface, three skills and the prompt name the amend tool and the seven reasons; every tool is served. |
| T-012 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R010` | `tests/test_surface_contracts.py::test_every_served_tool_has_a_tool_use_contract_and_a_prompt_link` | Every served tool has a contract and a link; every prompt is an agent definition; the session skill is linked. |
| T-013 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R011` | `tests/test_pack_extends_core.py` | No core term is redeclared and no retired IRI base remains. |
| T-014 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R014` | `tests/test_agent_rows.py` | The prompt `business_onboarding` has exactly one row and the row names only tools the prompt holds. |
| T-015 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R015` | `tests/test_agent_rows.py` | The prompt `erp_operator` has exactly one row and the row names only tools the prompt holds. |
| T-016 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R016` | `tests/test_agent_rows.py` | The prompt `erpnext-mcp-operator` has exactly one row and the row names only tools the prompt holds. |
| T-017 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R017` | `tests/test_agent_rows.py` | The prompt `hr_manager` has exactly one row and the row names only tools the prompt holds. |
| T-018 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R018` | `tests/test_agent_rows.py` | The prompt `sales_rep` has exactly one row and the row names only tools the prompt holds. |
| T-019 | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R019` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Row test entries

- `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R012`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013`: `tests/test_guard_distribution.py::test_the_two_wheels_each_install_only_their_own_package` builds both wheels and checks their members, the connector's requirement on the guard and the equal versions.
- `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R019`: `tests/test_tool_effects.py::test_every_served_tool_states_read_only_destructive_or_an_effect` — builds the real server and asserts every tool states its effect.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R012` | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R012` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R012` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013` | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013` (a guard wheel with a second top-level package or a connector wheel with the guard's package fails the member check). | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013` (the connector wheel lists `scion-erp-guard` in its requirements; without it the install lacks the binding the connector imports). | n/a: the two builds share no state. | n/a: each wheel is written whole or its build fails. | n/a: the same sources give the same wheels. | n/a: each build is bounded by the package size. | n/a: the wheels hold no credential. | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013` (the versions stay equal; a release of one without the other fails the version check; rolling back removes the requirement and restores the shared include). |
| `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R014` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
| `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R020` | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R020` (a served tool that states no effect fails the proving test) | n/a: the row declares a static table; it holds no runtime state | n/a: the row declares a static table; it holds no runtime state | n/a: the declaration and the served tools are read together by the proving test | n/a: reading a declaration is repeatable | n/a: the row sets no limit | `CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R020` (the effect declaration is what the caller's approval rules read) | n/a: removing the row restores the prior declaration |
