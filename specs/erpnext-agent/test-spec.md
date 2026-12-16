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

- `CONN-ERPNEXT-AGENT-R016`: `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` (with the ceiling, grounding and privacy tests beside it): the committed source validates against its shape, stays inside the sentence ceiling, names the document each sentence echoes, and holds no private content.
- `CONN-ERPNEXT-AGENT-R017`: `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` (with the release-asset embed test beside it): the recorded scene content digest matches the committed scene sources, and the README links the video by release asset URL.

- `CONN-ERPNEXT-AGENT-R015`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-ERPNEXT-AGENT-R015` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-ERPNEXT-AGENT-R015` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-ERPNEXT-AGENT-R016` | `CONN-ERPNEXT-AGENT-R016` (an empty sentence or a broken palette color refuses, named by the bound test) | n/a: the bound test reads no external service | n/a: one test process reads the files | n/a: validation refuses before any upload | n/a: the suite reruns identically | n/a: the suite bounds the run | n/a: the test reads the checkout only | n/a: no state persists between releases |
| `CONN-ERPNEXT-AGENT-R017` | `CONN-ERPNEXT-AGENT-R017` (a stale digest refuses before any upload) | n/a: the README holds a plain release URL | n/a: one release cuts per version | n/a: a missing asset fails the release procedure | n/a: cutting the release is idempotent | n/a: the release procedure bounds the run | n/a: only the owner cuts a release | n/a: a removed release fails the embed check |
