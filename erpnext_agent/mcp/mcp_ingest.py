"""MCP tool for native medulla ingestion of ERPNext DocType records.

CONCEPT:AU-KG.ingest.enterprise-source-extractor. Wire-First: lists a Frappe DocType
via the existing client and natively pushes the records into the knowledge graph as
typed OWL nodes (:Customer/:Supplier/:Item/:SalesOrder/:PurchaseOrder/:Invoice/:Employee).
Native-ingest failures propagate to the caller.

CONN-ERPNEXT-AGENT-R014: the tool takes an optional ``instance`` naming one
``ERPNEXT_INSTANCES`` entry; without it the default instance serves the call,
and the knowledge-graph nodes are tagged with the instance name they came from.
"""

from fastmcp import Context, FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from erpnext_agent.auth import get_client
from erpnext_agent.instances import effective_instance


def register_ingest_tools(mcp: FastMCP):
    """Register the ERPNext KG-ingestion tool."""

    # Reads ERPNext and changes only the graph, so it asks for no confirmation.
    @mcp.tool(
        tags={"ingest", "kg"},
        annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False),
    )
    async def erpnext_ingest(
        doctype: str = Field(
            default="Sales Order",
            description=(
                "Frappe DocType to list and ingest. One of: Customer, Supplier, Item, "
                "Sales Order, Purchase Order, Sales Invoice, Purchase Invoice, Employee."
            ),
        ),
        params_json: str = Field(
            default="{}",
            description=(
                "JSON string of list_documents kwargs (filters, fields, limit, "
                "limit_page_length, limit_start)."
            ),
        ),
        instance: str | None = Field(
            default=None,
            description=(
                "Name of the ERPNext instance to call (one entry of "
                "ERPNEXT_INSTANCES); the connector's default instance when "
                "omitted."
            ),
        ),
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """Natively ingest an ERPNext DocType into medulla as typed nodes.

        Lists records via the Frappe REST client and pushes them (with their party /
        line-item / department links) into the knowledge graph via the fast engine
        client. CONCEPT:AU-KG.ingest.enterprise-source-extractor.
        """
        import json as _json

        from erpnext_agent.kg_ingest import ingest_doctype

        if ctx:
            await ctx.info(f"Ingesting ERPNext {doctype} into the knowledge graph...")
        try:
            kwargs = _json.loads(params_json) if params_json else {}
        except Exception:  # noqa: BLE001
            return {"error": "Operation failed"}
        kwargs = {k: v for k, v in kwargs.items() if v is not None}

        # An unknown instance refuses here, listing the served names only.
        client = get_client(instance)

        try:
            resp = client.list_documents(doctype, **kwargs)
        except Exception:  # noqa: BLE001
            return {"error": "Failed to list configured records"}

        if isinstance(resp, dict):
            records = resp.get("data", resp.get("result", []))
        else:
            records = resp
        if not isinstance(records, list):
            records = [records] if records else []

        result = await ingest_doctype(
            doctype, records, instance=effective_instance(instance)
        )
        return {"doctype": doctype, "listed": len(records), "ingested": result}

    return None
