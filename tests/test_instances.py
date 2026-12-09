"""Named ERPNext instances — CONN-ERPNEXT-AGENT-R014 bound test.

Serves two local listeners, calls the ingest tool with and without ``instance``,
and asserts each listener saw only its own credential, headers and site host,
and that the ingested nodes carry the instance name (same DocType name from two
sites never merges into one node).
"""

from __future__ import annotations

import asyncio
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from typing import Any

import pytest
from medulla.generated.source_ingestion import SourceIngestionRequest
from scion_sdk.ingest import AcceptedContract, KnowledgeIngest

from erpnext_agent.kg_ingest import CONTRACT


class _Listener:
    """One local fake Frappe site; records every request it served."""

    def __init__(self) -> None:
        self.requests: list[dict[str, Any]] = []
        requests = self.requests

        class Handler(BaseHTTPRequestHandler):
            """Answers a Frappe Customer list and records what this site saw."""

            server_version = "FakeFrappe/1.0"

            def do_GET(self):
                requests.append({"path": self.path, "headers": dict(self.headers)})
                body = json.dumps(
                    {
                        "data": [
                            {
                                "name": "ACME",
                                "customer_name": "Acme",
                                "customer_group": "Services",
                            }
                        ],
                        "count": 1,
                    }
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args: Any) -> None:
                """Silence the request log."""

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        host, port = self._server.server_address
        return f"http://{host}:{port}"

    def __enter__(self) -> _Listener:
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class _FakeTransport:
    """Records every submitted ingest request; no medulla engine required."""

    def __init__(self) -> None:
        self.requests: list[SourceIngestionRequest] = []

    async def accepted_contract(self, _connector: str) -> AcceptedContract:
        return AcceptedContract(CONTRACT.digest)

    async def source_status(self, connector: str, stream: str) -> Any:
        return SimpleNamespace(
            connector=connector, stream=stream, accepted_checkpoint=None
        )

    async def submit(self, request: SourceIngestionRequest) -> Any:
        self.requests.append(request)
        return SimpleNamespace(
            affected_count=len(request.records),
            relationship_count=len(request.relationships),
        )


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R014")
def test_two_instances_use_their_own_credentials_headers_and_nodes(monkeypatch):
    with _Listener() as site_a, _Listener() as site_b:
        settings = {
            "ERPNEXT_INSTANCES": json.dumps(
                {
                    "site_a": {
                        "base_url": site_a.url,
                        "route_host": "site-a.example",
                        "access_headers": {"Authorization": "token aaa-secret"},
                    },
                    "site_b": {
                        "base_url": site_b.url,
                        "route_host": "site-b.example",
                        "access_headers": {"Authorization": "token bbb-secret"},
                    },
                }
            ),
            "ERPNEXT_DEFAULT_INSTANCE": "site_a",
        }

        def setting(key: str, default: Any = None, cast: Any = None) -> Any:
            return settings.get(key, default)

        # The settings reader is replaced where the connector and the SDK
        # instance map call it; the process environment is never touched.
        for module in (
            "erpnext_agent.auth.setting",
            "erpnext_agent.instances.setting",
            "scion_sdk.config.instances.setting",
        ):
            monkeypatch.setattr(module, setting)

        transport = _FakeTransport()
        service = KnowledgeIngest(transport, loop=None)
        monkeypatch.setattr("erpnext_agent.kg_ingest.current_ingest", lambda: service)

        from fastmcp import Client, FastMCP

        from erpnext_agent.mcp.mcp_ingest import register_ingest_tools

        mcp = FastMCP("erpnext-instances-test")
        register_ingest_tools(mcp)

        async def scenario() -> None:
            async with Client(mcp) as client:
                # Without ``instance`` the default instance serves the call.
                await client.call_tool(
                    "erpnext_ingest",
                    {"doctype": "Customer", "params_json": "{}"},
                )
                # With ``instance`` the named instance serves the call.
                await client.call_tool(
                    "erpnext_ingest",
                    {
                        "doctype": "Customer",
                        "params_json": "{}",
                        "instance": "site_b",
                    },
                )

        asyncio.run(scenario())

        # --- each listener saw only its own credential, headers and host -----
        assert len(site_a.requests) == 1, (
            "the default call reaches the default site once"
        )
        assert len(site_b.requests) == 1, "the named call reaches its own site once"

        seen_a = site_a.requests[0]
        seen_b = site_b.requests[0]
        assert seen_a["headers"]["Authorization"] == "token aaa-secret"
        assert seen_a["headers"]["Host"] == "site-a.example"
        assert seen_a["path"].startswith("/api/resource/Customer")
        assert seen_b["headers"]["Authorization"] == "token bbb-secret"
        assert seen_b["headers"]["Host"] == "site-b.example"
        assert seen_b["path"].startswith("/api/resource/Customer")

        # No cross-talk: neither listener saw the other's credential or host.
        assert "bbb-secret" not in json.dumps(seen_a)
        assert "site-b.example" not in json.dumps(seen_a)
        assert "aaa-secret" not in json.dumps(seen_b)
        assert "site-a.example" not in json.dumps(seen_b)

        # --- the ingested nodes carry the instance name ----------------------
        assert len(transport.requests) == 2
        first, second = transport.requests
        first_ids = {record.record_id for record in first.records}
        second_ids = {record.record_id for record in second.records}
        assert first_ids == {"erpnext:customer:site_a:ACME"}
        assert second_ids == {"erpnext:customer:site_b:ACME"}
        assert first.records[0].payload["instance"] == "site_a"
        assert second.records[0].payload["instance"] == "site_b"
        # The same DocType name from two sites never merges into one node.
        assert first_ids.isdisjoint(second_ids)
