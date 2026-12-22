# Seam: tax facts from the billing venue (MEDULLA-BUSINESS-OPS-R005)

Provider: erpnext-agent CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R030
Consumer: medulla MEDULLA-BUSINESS-OPS-R005

## Wire shape

The billing venue serves its tax surfaces — tax rates and rules, tax templates and the tax lines of billed documents — through the connector's served document surface (`CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R030`). The engine's business-operations family sources those venue records as tax facts (`MEDULLA-BUSINESS-OPS-R005`): registrations, rates and returns enter the graph with the venue's provenance on each record, and a tax rate joins to the items and invoices it applies to. The venue stays authoritative for tax; the engine computes none.

## Refusal codes

No new codes on this seam: the served surface's own refusals (`CONN-ERPNEXT-AGENT-CONNECTOR-CONTENT-R010`) govern an unknown document; the engine's record and join refusals are the business-operations family's.

## Authoritative types

The tax documents and their fields are the venue's; the served tool declarations are the connector's; the tax fact records and their joins are the engine's.

## Test vectors

`tests/test_tax_surfaces.py::test_tax_documents_are_served_through_the_document_surface` (planned) proves the served surface; the engine proves the sourced records in its business-operations suite.
