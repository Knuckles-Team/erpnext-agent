# CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R002 Resolve the ontology classes for supplier, item, purchase order and customer.
- [x] T003 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R003 Proven business workflows ship as served skills.
- [x] T004 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R004 The operator prompt names the served tools and the workflow skills.
- [x] T005 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R005 Every ontology class rolls up to medulla core by subclassing.
- [x] T006 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R006 The ontology records the served surface and its links.
- [x] T007 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R007 The ontology locates each class's data and how medulla federates it.
- [x] T008 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R008 Each business role has a complete agent-definition prompt.
- [ ] T009 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009 The document lifecycle machine is described in the ontology.
- [ ] T010 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.1 State, transition and machine classes roll up to the core vocabulary.
- [ ] T011 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.2 The ontology states equal the code enum and replace the raw docStatus.
- [ ] T012 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R009.3 Surface, skills and prompts name the amend tool and the refusals.
- [ ] T013 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R010 The surface is complete: contracts, agent-definition prompts, session skill.
- [x] T014 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R011 Pack extends only the core ontology.
- [ ] T015 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R012 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [ ] T016 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R013 Build the Frappe guard app as its own distribution released before the connector, keep the connector wheel to its own package and bind the wheel test.
- [ ] T017 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R014 ERPNext Business Onboarding Agent agent.
- [ ] T018 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R015 ERPNext ERP Operator agent.
- [ ] T019 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R016 Erpnext-Mcp Operator agent.
- [ ] T020 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R017 ERPNext HR Manager agent.
- [ ] T021 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R018 ERPNext Sales Representative agent.
- [ ] T022 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R019 The connector declares what it provides to the core.
- [ ] T023 [US1] CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R020 Every hand-written tool states its effect: read, write or destructive.
