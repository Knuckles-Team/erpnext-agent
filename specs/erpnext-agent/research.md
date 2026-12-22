# CONN-ERPNEXT-AGENT — Research

## Grounding

- Customer from a local lead: `erpnext_agent/api/api_client_crm.py:246` and `:262` need a lead or an opportunity inside the same system.
- Mapped documents: `erpnext_agent/api/api_client_resource.py:286` returns an unsaved draft.

## Assumptions

- A-1: A site has a field for an external reference on the customer and the quotation. Status: decided D-2. Decision: the tool refuses with `INVALID_INPUT` and names the missing field; an operator adds it.

## Gap sweep

- crud: n/a: the connector stores no record
- consumers: `CONN-ERPNEXT-AGENT-R016.4`
- config: n/a: no new setting
- docs: n/a: the tool descriptions and the README table document the tools
- observability: n/a: the SDK records each call without its values
- security-privacy: n/a: the contact values stay in the business system under its roles
- performance: n/a: bounded pages under the SDK limits
- deploy: n/a: a connector release carries it
- non-goals: n/a: no document is submitted by these tools

## Contradictions

- same-repo: none found
- cross-repo-index: none found
- constitution: none found
- ecosystem-boundaries: none found

## Decisions

- D-1: The connector takes a neutral handoff record and names no other customer system.
- D-2: The external reference is the idempotency key.
- D-3: Design of `CONN-ERPNEXT-AGENT-R016`: one module `erpnext_agent/mcp/mcp_handoff.py`, existing client methods, no state.

## Alternatives

- A lead in this system for each external prospect. Rejected: two pipelines would hold one prospect.

## Review

- Author: spec group home
- Reviewer: pending
