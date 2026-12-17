# scion-erp-guard

The Frappe server app that makes a governed ERPNext invoice write happen once. It runs on the
Frappe site, not on the MCP host, and has its own release cycle at the same version as
`erpnext-agent`.

## Install

On the Frappe machine, at the same version as the connector:

```bash
pip install "scion-erp-guard==<connector version>"
bench --site <site> install-app scion_erp_guard
```

Add `scion_erp_guard` to the bench app list first, then set the site setting
`scion_invoice_tenant_bindings`: a mapping from each authorized Frappe API user to exactly one
tenant identifier. Missing or mismatched bindings refuse the call. The user still needs ERPNext
permissions to create and read the invoice.

The POST-only endpoints are `scion_erp_guard.api.reserve_invoice`,
`scion_erp_guard.api.create_invoice_once` and `scion_erp_guard.api.reconcile_invoice`. The site
must keep Frappe's request transaction and the unique claim table. A missing claim returns
`unknown`; it never authorizes a retry. Installing the app does not authorize a connector or an
invoice. The connector's own install page is in the `erpnext-agent` documentation.
