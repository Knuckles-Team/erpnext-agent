"""A call reaches only the document or the method it names."""

import ast
import asyncio
from pathlib import Path

import pytest
import requests
from fastmcp import Client
from scion_sdk.connector import build_server
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.call_context import APPROVAL_META_KEY

import erpnext_agent
from erpnext_agent.api_client import Api

DOTTED = [
    "",
    " ",
    ".",
    "..",
    "../User/u",
    "a/../../method/logout",
    "..\\User",
    "%2e%2e",
    "%2E%2e%2fUser",
    "%252e%252e",
]
NAMES = {
    "GET": lambda api, value: api.get_document("Item", value),
    "GET type": lambda api, value: api.get_document(value, "i"),
    "GET list": lambda api, value: api.list_documents(value),
    "POST": lambda api, value: api.create_document(value, {}),
    "PUT": lambda api, value: api.update_document("Item", value, {}),
    "DELETE": lambda api, value: api.delete_document("Item", value),
    "DELETE type": lambda api, value: api.delete_document(value, "i"),
}
METHODS = {
    "call": lambda api, value: api.call_method(value),
    "mapped": lambda api, value: api.make_mapped_document(value, "Q-1"),
    "document": lambda api, value: api.run_document_method("Item", "i", value),
}
NOT_A_METHOD = [
    "",
    ".",
    "..",
    "../resource/User",
    "frappe/client",
    "frappe..client",
    ".frappe",
    "frappe.",
    "frappe.client?x=1",
    "frappe.client#x",
    "frappe%2eclient",
    "frappe client",
    "frappe.client\n",
    "http://other.example/x",
]


@pytest.fixture
def sent(monkeypatch) -> list[str]:
    """Method and path of every request that reaches the network layer."""
    seen: list[str] = []

    def send(self, request, **kwargs):
        response = requests.Response()
        response.status_code = 200
        response._content = b"{}"
        response.request, response.url = request, request.url
        seen.append(f"{request.method} {request.path_url}")
        return response

    monkeypatch.setattr(requests.adapters.HTTPAdapter, "send", send)
    return seen


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R020")
@pytest.mark.parametrize("value", DOTTED)
@pytest.mark.parametrize("call", NAMES)
def test_a_name_with_a_dot_segment_sends_nothing(call, value, sent) -> None:
    with pytest.raises(RefusalError) as refused:
        NAMES[call](Api(base_url="http://erp.test"), value)
    assert refused.value.reason == "INVALID_ARGUMENT"
    assert sent == []


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R020")
@pytest.mark.parametrize("value", NOT_A_METHOD)
@pytest.mark.parametrize("call", METHODS)
def test_a_method_that_is_no_dotted_name_sends_nothing(call, value, sent) -> None:
    with pytest.raises(RefusalError) as refused:
        METHODS[call](Api(base_url="http://erp.test"), value)
    assert refused.value.reason == "INVALID_ARGUMENT"
    assert sent == []


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R020")
@pytest.mark.parametrize(
    "name,wire",
    [
        ("Main Store - Z", "Main%20Store%20-%20Z"),
        ("INV/2026/001", "INV%2F2026%2F001"),
        ("v1.2..3", "v1.2..3"),
        ("a?b#c&d", "a%3Fb%23c%26d"),
        ("50%", "50%25"),
    ],
)
def test_a_name_is_data_and_is_sent_as_one_segment(name, wire, sent) -> None:
    api = Api(base_url="http://erp.test")
    api.delete_document("Sales Invoice", name)
    assert sent == [f"DELETE /api/resource/Sales%20Invoice/{wire}"]


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R020")
def test_the_served_method_call_reaches_only_a_method(monkeypatch, sent) -> None:
    monkeypatch.setenv("ERPNEXT_URL", "http://erp.test")
    monkeypatch.setenv("AUTH_TYPE", "none")

    async def call(method: str):
        async with Client(build_server("erpnext_agent", command_args=[])[1]) as client:
            return await client.call_tool(
                "erpnext_call_method",
                {"method": method, "confirm": True},
                raise_on_error=False,
                meta={APPROVAL_META_KEY: "approval:1"},
            )

    assert asyncio.run(call("../resource/User")).is_error
    assert sent == []
    assert not asyncio.run(call("frappe.ping")).is_error
    assert sent == ["POST /api/method/frappe.ping"]


@pytest.mark.spec("CONN-ERPNEXT-AGENT-R020")
def test_no_other_code_puts_an_argument_into_an_address() -> None:
    """A known place is its file, function and argument; a second one in it is found too."""
    allowed = {"_segment", "_method_name"}
    found = []

    def visit(node: ast.AST, file: str, function: str) -> None:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            function = node.name
        if isinstance(node, ast.JoinedStr):
            text = "".join(
                str(part.value)
                for part in node.values
                if isinstance(part, ast.Constant)
            )
            for part in node.values if "/api/" in text else ():
                if isinstance(part, ast.FormattedValue):
                    value = ast.unparse(part.value)
                    fixed = value.rpartition(".")[2].isupper()
                    if value.partition("(")[0] not in allowed and not fixed:
                        found.append(f"{file} {function} {value}")
        for child in ast.iter_child_nodes(node):
            visit(child, file, function)

    for path in sorted(Path(erpnext_agent.__file__).parent.rglob("*.py")):
        visit(ast.parse(path.read_text()), path.name, "")
    assert found == ["invoice_guard_client.py _post method"]
