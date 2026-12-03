"""CONN-ERPNEXT-AGENT-R013: the access-proxy headers and the site host reach every request."""

import http.server
import json
import logging
import threading

import pytest

from erpnext_agent.api.api_client_base import ErpNextApiError
from erpnext_agent.auth import get_client

PROXY = {
    "CF-Access-Client-Id": "proxy-id-value",
    "CF-Access-Client-Secret": "proxy-secret-value",
}


class _Listener:
    def __init__(self, status=200, body=None):
        self.requests = []
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                outer.requests.append(dict(self.headers.items()))
                payload = json.dumps(
                    body if body is not None else {"data": []}
                ).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def listener():
    created = []

    def make(**kwargs):
        created.append(_Listener(**kwargs))
        return created[-1]

    yield make
    for item in created:
        item.close()


def _configure(monkeypatch, listener, **env):
    monkeypatch.setenv("ERPNEXT_URL", listener.url)
    for name in ("ERPNEXT_TOKEN", "ERPNEXT_ACCESS_HEADERS", "ERPNEXT_ROUTE_HOST"):
        monkeypatch.delenv(name, raising=False)
    for name, value in env.items():
        monkeypatch.setenv(name, value)


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R013")
def test_proxy_headers_and_site_host_are_sent_with_the_frappe_credential(
    monkeypatch, listener, caplog
):
    server = listener()
    _configure(
        monkeypatch,
        server,
        ERPNEXT_TOKEN="key:secret",
        ERPNEXT_ACCESS_HEADERS=json.dumps(PROXY),
        ERPNEXT_ROUTE_HOST="site.example",
    )
    client = get_client()
    client.list_documents("Supplier")
    client.get_document("Supplier", "SUP-1")

    assert len(server.requests) == 2
    for seen in server.requests:
        assert seen["Authorization"] == "token key:secret"
        assert seen["CF-Access-Client-Id"] == "proxy-id-value"
        assert seen["CF-Access-Client-Secret"] == "proxy-secret-value"
        assert seen["Host"] == "site.example"

    # a login with a username and password carries the same headers on its first call
    login = listener()
    _configure(
        monkeypatch,
        login,
        ERPNEXT_ACCESS_HEADERS=json.dumps(PROXY),
        ERPNEXT_ROUTE_HOST="site.example",
        ERPNEXT_AGENT_USERNAME="user",
        ERPNEXT_AGENT_PASSWORD="pass",
    )
    get_client().list_documents("Supplier")
    first = login.requests[0]
    assert first["Authorization"].startswith("Basic ")
    assert first["CF-Access-Client-Id"] == "proxy-id-value"
    assert first["Host"] == "site.example"

    # the proxy values never reach an error message or a log record
    refusing = listener(status=403, body={"message": "denied proxy-secret-value"})
    _configure(
        monkeypatch,
        refusing,
        ERPNEXT_TOKEN="key:secret",
        ERPNEXT_ACCESS_HEADERS=json.dumps(PROXY),
    )
    with caplog.at_level(logging.DEBUG):
        with pytest.raises(ErpNextApiError) as refused:
            get_client().list_documents("Supplier")
    assert "proxy-secret-value" not in str(refused.value)
    assert "proxy-secret-value" not in caplog.text

    # with neither setting the request is unchanged
    plain = listener()
    _configure(monkeypatch, plain, ERPNEXT_TOKEN="key:secret")
    get_client().list_documents("Supplier")
    seen = plain.requests[0]
    assert not {name.lower() for name in seen} & {
        "cf-access-client-id",
        "cf-access-client-secret",
    }
    assert seen["Host"] == plain.url.removeprefix("http://")
    assert seen["Authorization"] == "token key:secret"
