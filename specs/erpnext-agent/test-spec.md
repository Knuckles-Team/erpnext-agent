# CONN-ERPNEXT-AGENT — Test specification

| Case | Fixture/action | Expected result |
| --- | --- | --- |
| VER-T1 | Read `erpnext_agent.__version__` and the `pyproject.toml` project version | They are equal |
| OPS-T1 | Call each typed operation on `Api` with `request` patched | Each sends its one documented Frappe verb, path and parameters (`CONN-ERPNEXT-AGENT-R005`) |
| ERR-T1 | Build the error from a Frappe 417 body with `_server_messages` and `exc` | Message is `API error: 417 <exc_type>: <reason>`; no traceback text (`CONN-ERPNEXT-AGENT-R006`) |
| AC-T2 | Parse every access contract and list the served tools | Each contract's tool is served and its parameters are in the tool's input schema (`CONN-ERPNEXT-AGENT-R007`) |
| HR-T1 | Call each HR method on `Api` with `request` patched | Each sends its documented Frappe path, verb and body; submittable HR documents are submitted after insert; leave decisions set status then submit (`CONN-ERPNEXT-AGENT-R008`) |
| CRM-T1 | Call each CRM method on `Api` with `request` patched | Each sends its documented path and body; mapped drafts are completed and saved; communications are records only (`CONN-ERPNEXT-AGENT-R009`) |
| ONB-T1 | Plan, apply, apply again and verify a spec against an in-memory Frappe | The dry run writes nothing; apply creates each record once and verifies; the second apply writes nothing; the wizard runs only when planned and confirmed (`CONN-ERPNEXT-AGENT-R010`) |
| LIFE-T1 | Apply every state and event pair to `transition`; legal ids `draft-save`, `draft-submit`, `submitted-cancel`, `cancelled-amend` | Each legal pair returns its declared state; every other pair raises `IllegalTransition` with a reason code (`CONN-ERPNEXT-AGENT-R011.1`) |
| LIFE-T2 | Submit a Draft, a Submitted, a Cancelled and a non-submittable document with `request` patched | Only the Draft posts; the others raise before any POST (`CONN-ERPNEXT-AGENT-R011.2`) |
| LIFE-T3 | Cancel documents in each state, with submitted links, and with a stale `modified` | Only a linked-free, fresh Submitted document posts; each refusal names its reason (`CONN-ERPNEXT-AGENT-R011.3`) |
| LIFE-T4 | Amend a Draft, a Submitted and a Cancelled document | Only the Cancelled one yields a new Draft with `amended_from` (`CONN-ERPNEXT-AGENT-R011.4`) |
| LIFE-T5 | Ingest Sales Order records with docstatus 0, 1 and 2 | Nodes carry `documentState` Draft, Submitted, Cancelled and no raw integer (`CONN-ERPNEXT-AGENT-R011.5`) |
| LIFE-T6 | Call the served submit, cancel and amend tools in every state against the in-memory server | A refused call records zero write requests and the error carries the reason code (`CONN-ERPNEXT-AGENT-R011.6`) |
| LIFE-T7 | Build the descriptor and drive a governed proposal in every state | The descriptor equals the table; an illegal move or stale `modified` refuses with zero API calls (`CONN-ERPNEXT-AGENT-R011.7`) |

Proof: `tests/test_version.py::test_reported_version_matches_the_released_package` (`CONN-ERPNEXT-AGENT-R001`).
# Synthetic access contracts (CONN-ERPNEXT-AGENT-R002)

`tests/test_access_contracts.py::test_served_access_contracts_match_synthetic_provider`
compares the parsed contracts with the served synthetic supplier and purchase-order data.

## Rows awaiting bound tests
- `CONN-ERPNEXT-AGENT-R003`: planned proof `tests/test_access_contracts.py::test_supplier_rows_match_recorded_response`. Expected: rows read through the declared supplier contract equal the recorded response rows with key name and label supplier_name. Refusal: a row missing the key field name fails the comparison.
- `CONN-ERPNEXT-AGENT-R004`: planned proof `tests/test_access_contracts.py::test_supplier_and_purchase_order_fields_match_recorded_fixture`. Expected: the served tool returns exactly the contract fields for the recorded Supplier and Purchase Order rows. Refusal: a field outside the pinned contract set in the recorded row fails the exact-fields assertion.

## Adoption of scion-sdk 0.10.0 (`CONN-ERPNEXT-AGENT-R012`)

| Requirement | Test | Observation |
|---|---|---|
| `CONN-ERPNEXT-AGENT-R012` | `tests/test_scion_sdk_0_10_imports.py::test_every_scion_sdk_import_resolves_on_the_pinned_release` | Every `scion_sdk` import resolves on the pinned release; a removed path fails the test. |

## Access proxy headers and named instances

| Requirement | Test | Observation |
|---|---|---|
| `CONN-ERPNEXT-AGENT-R013` | `tests/test_api_client_headers.py::test_proxy_headers_and_site_host_are_sent_with_the_frappe_credential` | The listener receives the proxy headers, the site host and the Frappe credential; empty settings send none of them. |
| `CONN-ERPNEXT-AGENT-R014` | `tests/test_instances.py::test_two_instances_use_their_own_credentials_headers_and_nodes` | Each listener sees only its own credential, headers and site host; nodes carry the instance name. |

## Row test entries

- `CONN-ERPNEXT-AGENT-R015`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
- `CONN-ERPNEXT-AGENT-R016.1`: `tests/test_handoff.py::test_one_customer_per_external_reference` (planned, L1). Expected: Exactly one customer holds the external reference. Refusals asserted: POSSIBLE_DUPLICATE, INVALID_INPUT, PERMISSION_DENIED.
- `CONN-ERPNEXT-AGENT-R016.2`: `tests/test_handoff.py::test_a_quotation_stays_a_draft_and_unknown_items_refuse` (planned, L1). Expected: One draft quotation holds the lines and the external reference. Refusals asserted: ITEM_UNKNOWN, PRICE_MISSING, CUSTOMER_NOT_FOUND.
- `CONN-ERPNEXT-AGENT-R016.3`: `tests/test_handoff.py::test_the_chain_creates_drafts_only` (planned, L1). Expected: The next draft holds the lines of the source document and its reference. Refusals asserted: SOURCE_NOT_SUBMITTED, INVALID_INPUT.
- `CONN-ERPNEXT-AGENT-R016.4`: `tests/test_handoff.py::test_the_sales_prompt_covers_the_handoff_tools` (planned, L1). Expected: The prompt lists the three tools and its approvals name each of them. Refusals asserted: none.
- `CONN-ERPNEXT-AGENT-R018`: `tests/test_reviewed_effects.py::test_every_served_tool_has_its_reviewed_effect` and `tests/test_reviewed_effects.py::test_a_change_sends_nothing_without_approval_and_confirmation`.
- `CONN-ERPNEXT-AGENT-R019`: `tests/test_business_onboarding.py::test_a_call_that_names_no_approved_plan_fails`, `tests/test_business_onboarding.py::test_apply_refuses_a_plan_that_is_not_the_current_one` and `tests/test_business_onboarding.py::test_the_wizard_runs_only_with_the_digest_of_its_planned_step`.
- `CONN-ERPNEXT-AGENT-R020`: `tests/test_request_paths.py::test_a_name_with_a_dot_segment_sends_nothing`, `tests/test_request_paths.py::test_a_method_that_is_no_dotted_name_sends_nothing`, `tests/test_request_paths.py::test_a_name_is_data_and_is_sent_as_one_segment`, `tests/test_request_paths.py::test_the_served_method_call_reaches_only_a_method` and `tests/test_request_paths.py::test_no_other_code_puts_an_argument_into_an_address`.
- `CONN-ERPNEXT-AGENT-R021`: `tests/test_wheel_content.py::test_the_package_search_finds_only_the_connector` observes one top-level name; `::test_the_connector_binds_an_invoice_without_the_app` binds an invoice while the app cannot be imported; `::test_both_sides_bind_an_invoice_with_the_same_text` compares the two files.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-ERPNEXT-AGENT-R015` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-ERPNEXT-AGENT-R015` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-ERPNEXT-AGENT-R016.1` | A bad argument refuses at the preview and nothing is written (`CONN-ERPNEXT-AGENT-R016.1`) | An unreachable upstream refuses and nothing is assumed written (`CONN-ERPNEXT-AGENT-R016.1`) | The preview binds the current record, and a changed record refuses the write (`CONN-ERPNEXT-AGENT-R016.1`) | A partial result names each written and each unwritten item (`CONN-ERPNEXT-AGENT-R016.1`) | A repeat with the same idempotency key returns the first result (`CONN-ERPNEXT-AGENT-R016.1`) | The batch cap refuses a larger request before the first call (`CONN-ERPNEXT-AGENT-R016.1`) | The write runs only on a confirmed plan and the service account permission (`CONN-ERPNEXT-AGENT-R016.1`) | n/a: the write keeps no local state to migrate |
| `CONN-ERPNEXT-AGENT-R016.2` | A bad argument refuses at the preview and nothing is written (`CONN-ERPNEXT-AGENT-R016.2`) | An unreachable upstream refuses and nothing is assumed written (`CONN-ERPNEXT-AGENT-R016.2`) | The preview binds the current record, and a changed record refuses the write (`CONN-ERPNEXT-AGENT-R016.2`) | A partial result names each written and each unwritten item (`CONN-ERPNEXT-AGENT-R016.2`) | A repeat with the same idempotency key returns the first result (`CONN-ERPNEXT-AGENT-R016.2`) | The batch cap refuses a larger request before the first call (`CONN-ERPNEXT-AGENT-R016.2`) | The write runs only on a confirmed plan and the service account permission (`CONN-ERPNEXT-AGENT-R016.2`) | n/a: the write keeps no local state to migrate |
| `CONN-ERPNEXT-AGENT-R016.3` | A bad argument refuses at the preview and nothing is written (`CONN-ERPNEXT-AGENT-R016.3`) | An unreachable upstream refuses and nothing is assumed written (`CONN-ERPNEXT-AGENT-R016.3`) | The preview binds the current record, and a changed record refuses the write (`CONN-ERPNEXT-AGENT-R016.3`) | A partial result names each written and each unwritten item (`CONN-ERPNEXT-AGENT-R016.3`) | A repeat with the same idempotency key returns the first result (`CONN-ERPNEXT-AGENT-R016.3`) | The batch cap refuses a larger request before the first call (`CONN-ERPNEXT-AGENT-R016.3`) | The write runs only on a confirmed plan and the service account permission (`CONN-ERPNEXT-AGENT-R016.3`) | n/a: the write keeps no local state to migrate |
| `CONN-ERPNEXT-AGENT-R016.4` | The content check fails the build and names the file (`CONN-ERPNEXT-AGENT-R016.4`) | A missing named tool or skill fails the build (`CONN-ERPNEXT-AGENT-R016.4`) | n/a: packaged files are read-only at run time | n/a: the package builds whole or not at all | Two generations give the same bytes (`CONN-ERPNEXT-AGENT-R016.4`) | n/a: the content is a fixed set of packaged files | n/a: packaged content is public and holds no credential | A new release replaces the content by digest and the last good release keeps serving on a refusal (`CONN-ERPNEXT-AGENT-R016.4`) |
| `CONN-ERPNEXT-AGENT-R018` | n/a: the row takes no input | n/a: the declarations are part of the package | n/a: the declarations are constants | n/a: the server builds whole or not at all | n/a: a refused call sent nothing | n/a: listing tools sends no request | `CONN-ERPNEXT-AGENT-R018` (a change without an approval or a confirmation is refused) | `CONN-ERPNEXT-AGENT-R018` (a new or renamed tool fails the test until it is reviewed) |
| `CONN-ERPNEXT-AGENT-R019` | `CONN-ERPNEXT-AGENT-R019` (an invented digest is refused) | n/a: the digest needs the standard library only | `CONN-ERPNEXT-AGENT-R019` (a record that changed after the plan changes the digest, so the call is refused) | `CONN-ERPNEXT-AGENT-R010` (a new plan lists what is still missing) | `CONN-ERPNEXT-AGENT-R019` (a repeated apply is refused, because the plan has changed) | n/a: the client timeout bounds each request, as for every call | `CONN-ERPNEXT-AGENT-R018` (both tools ask for an approval and a confirmation) | `CONN-ERPNEXT-AGENT-R019` (a caller of the old form fails and writes nothing) |
| `CONN-ERPNEXT-AGENT-R020` | `CONN-ERPNEXT-AGENT-R020` (an empty name, a dot segment and a method of another form are refused) | n/a: the check uses the standard library only | n/a: no state is shared across calls | `CONN-ERPNEXT-AGENT-R020` (the refusal comes before any request) | n/a: a refused call sent nothing | n/a: the client timeout bounds the request | `CONN-ERPNEXT-AGENT-R020` (an approval for one method cannot reach another address) | n/a: ordinary names are sent as before |
| `CONN-ERPNEXT-AGENT-R021` | n/a: the row takes no input | `CONN-ERPNEXT-AGENT-R021` (the connector binds an invoice when the app is absent) | n/a: the package content is fixed at build time | `CONN-ERPNEXT-AGENT-R021` (one changed file of the two fails the test) | n/a: a build has no state | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-ERPNEXT-AGENT-R021` (a new top-level folder is not packaged) |
