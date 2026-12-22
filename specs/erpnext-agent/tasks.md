# CONN-ERPNEXT-AGENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-ERPNEXT-AGENT-R001 Connector reports its released version.
- [x] T002 [US1] CONN-ERPNEXT-AGENT-R002 Supplier and purchase-order access fields match served tool data.
- [ ] T003 [US1] CONN-ERPNEXT-AGENT-R003 Supplier table recorded response.
- [ ] T004 [US1] CONN-ERPNEXT-AGENT-R004 Supplier and purchase-order contract fields and recorded fixture.
- [x] T005 [US1] CONN-ERPNEXT-AGENT-R005 Every Frappe business operation is its own typed tool.
- [x] T006 [US1] CONN-ERPNEXT-AGENT-R006 A refused call returns the server's reason.
- [x] T007 [US1] CONN-ERPNEXT-AGENT-R007 Every access contract names a served tool and only its parameters.
- [x] T008 [US1] CONN-ERPNEXT-AGENT-R008 Every HR operation is its own typed tool.
- [x] T009 [US1] CONN-ERPNEXT-AGENT-R009 Every CRM operation is its own typed tool.
- [x] T010 [US1] CONN-ERPNEXT-AGENT-R010 Business onboarding is validated, dry-run first, idempotent and verified.
- [ ] T011 [US1] CONN-ERPNEXT-AGENT-R011 Document lifecycle is one explicit state machine.
- [ ] T012 [US1] CONN-ERPNEXT-AGENT-R011.1 Declare the machine and its single transition function.
- [ ] T013 [US1] CONN-ERPNEXT-AGENT-R011.2 Submit needs a Draft of a submittable doctype.
- [ ] T014 [US1] CONN-ERPNEXT-AGENT-R011.3 Cancel needs a Submitted document with no submitted links and a fresh modified stamp.
- [ ] T015 [US1] CONN-ERPNEXT-AGENT-R011.4 Amend needs a Cancelled document and has its own tool.
- [ ] T016 [US1] CONN-ERPNEXT-AGENT-R011.5 Lifecycle state is one typed field in the knowledge-graph mirror.
- [ ] T017 [US1] CONN-ERPNEXT-AGENT-R011.6 Wiring and hot-path proof: an illegal move never reaches the server.
- [ ] T018 [US1] CONN-ERPNEXT-AGENT-R011.7 Declare the descriptor and refuse through the SDK writeback guard.
- [ ] T019 [US1] CONN-ERPNEXT-AGENT-R012 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [ ] T020 [US1] CONN-ERPNEXT-AGENT-R013 Access-proxy service token and site host reach every request.
- [ ] T021 [US1] CONN-ERPNEXT-AGENT-R014 Named ERPNext instances in one process.
- [x] T022 [US1] CONN-ERPNEXT-AGENT-R015 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.
- [ ] T023 [US1] CONN-ERPNEXT-AGENT-R016.1 A customer comes from a handoff once
- [ ] T024 [US1] CONN-ERPNEXT-AGENT-R016.2 The quotation starts as a draft
- [ ] T025 [US1] CONN-ERPNEXT-AGENT-R016.3 Quotation to invoice goes through the document lifecycle
- [ ] T026 [US1] CONN-ERPNEXT-AGENT-R016.4 The sales prompt covers the handoff
- [x] T027 [US1] CONN-ERPNEXT-AGENT-R018 Declare the effect of every tool and bind the reviewed list.
- [x] T028 [US1] CONN-ERPNEXT-AGENT-R019 Bind the onboarding and the setup wizard to the digest of the approved plan.
- [x] T029 [US1] CONN-ERPNEXT-AGENT-R020 Keep every document type and name one path segment and take only a dotted method name.
- [x] T030 [US1] CONN-ERPNEXT-AGENT-R021 Keep the ERP server's app out of the wheel and give the connector its own binding module.
