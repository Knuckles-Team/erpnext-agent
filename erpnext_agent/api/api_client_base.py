import json
from collections.abc import Mapping
from typing import Any
from urllib.parse import urljoin

import requests
from scion_sdk.http.options import HttpClientOptions
from scion_sdk.httpsupport.auth import AuthHeaderInjector
from scion_sdk.tls.profile import ResolvedTLSProfile
from scion_sdk.tls.resolve import resolve_tls_profile


class ErpNextApiError(Exception):
    """A Frappe REST call failed; carries the server's own reason.

    Frappe answers a refused write with an HTTP 4xx/5xx body holding
    ``exc_type`` and ``_server_messages`` (a JSON list of JSON-encoded
    message objects). The reason ("Could not find Gender: X", "Customer is
    mandatory") is what an agent needs to correct the call, so it is kept;
    the server traceback (``exc``) is never copied.
    """

    def __init__(self, status: int, exc_type: str | None, messages: list[str]):
        self.status = status
        self.exc_type = exc_type
        self.messages = messages
        reason = "; ".join(messages) if messages else "no server message"
        kind = f" {exc_type}" if exc_type else ""
        super().__init__(f"API error: {status}{kind}: {reason}")


def _strip_html(text: str) -> str:
    import re

    return re.sub(r"<[^>]+>", "", text).strip()


def frappe_error(status: int, body: str) -> ErpNextApiError:
    """Build an :class:`ErpNextApiError` from a Frappe error response body."""
    try:
        payload = json.loads(body)
    except ValueError:
        return ErpNextApiError(status, None, [])
    if not isinstance(payload, dict):
        return ErpNextApiError(status, None, [])
    messages: list[str] = []
    raw = payload.get("_server_messages")
    if isinstance(raw, str):
        try:
            for item in json.loads(raw):
                try:
                    entry = json.loads(item) if isinstance(item, str) else item
                except ValueError:
                    entry = {"message": item}
                text = entry.get("message") if isinstance(entry, dict) else entry
                if text:
                    messages.append(_strip_html(str(text)))
        except ValueError:
            pass
    if not messages:
        exception = payload.get("exception") or payload.get("message")
        if isinstance(exception, str) and exception:
            messages.append(_strip_html(exception.splitlines()[-1]))
    exc_type = payload.get("exc_type")
    return ErpNextApiError(
        status, exc_type if isinstance(exc_type, str) else None, messages
    )


class ApiClientBase:
    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        username: str | None = None,
        password: str | None = None,
        tls_profile: ResolvedTLSProfile | None = None,
        access_auth: AuthHeaderInjector | None = None,
        route_host: str | None = None,
        headers: Mapping[str, str] | None = None,
        tls_profile_ref: str | None = None,
    ):
        base_url = base_url.rstrip("/")
        if base_url.endswith("/api"):
            base_url = base_url[:-4].rstrip("/")
        self.base_url = base_url
        self.route_host = route_host
        self.token = token
        self.username = username
        self.password = password
        # A named instance can carry its own TLS profile as a secret reference
        # (CONN-ERPNEXT-AGENT-R014); the reference resolves through the SDK's
        # TLS catalog like the service default.
        self.tls_profile = tls_profile or resolve_tls_profile(
            "erpnext_agent", profile_ref=tls_profile_ref
        )
        self._session = self.tls_profile.configure_requests_session(requests.Session())
        # The access proxy's service-token pair and the site host travel with
        # every request, ahead of and beside the Frappe credential.
        self._access_secrets: list[str] = []
        if access_auth is not None:
            self._session.headers.update(access_auth.headers())
            self._access_secrets = access_auth.secrets()
        if headers:
            # One named instance's own access headers (CONN-ERPNEXT-AGENT-R014):
            # they travel with every request of this client only. Their values
            # are credentials, so they join the redaction set.
            self._session.headers.update(headers)
            self._access_secrets.extend(headers.values())
        if route_host is not None:
            # Validates the bare host name with an optional port.
            HttpClientOptions(base_url="https://site.invalid", route_host=route_host)
            self._session.headers["Host"] = route_host

        # Per-request auth state (the token is never stored in session
        # headers, so a headers dump cannot leak it). The defaults keep the
        # no-token paths (basic auth, access-header injection) working.
        self._static_token = False
        self._token_auth_prefix = ""
        self._token_value = ""

        if token:
            # Store token securely (not in session headers to prevent accidental logging)
            if not token.startswith("Bearer ") and not token.startswith("token "):
                if ":" in token:
                    self._token_auth_prefix = "token "
                    self._token_value = token
                else:
                    self._token_auth_prefix = "Bearer "
                    self._token_value = token
            else:
                self._token_auth_prefix = ""
                self._token_value = token
            self._static_token = True
        elif username and password:
            self._session.auth = (username, password)

    def _redact(self, text: str) -> str:
        for secret in self._access_secrets:
            text = text.replace(secret, "[redacted]")
        return text

    def close(self) -> None:
        """Release transport resources and runtime-only TLS material."""
        self._session.close()
        self.tls_profile.cleanup()

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        data: Any | None = None,
        files: dict[str, Any] | None = None,
    ) -> Any:
        if endpoint.startswith("http"):
            url = endpoint
        else:
            url = urljoin(self.base_url, endpoint)

        if files is None:
            headers = {"Content-Type": "application/json"}
            if self._static_token:
                auth_val = f"{self._token_auth_prefix}{self._token_value}"
                headers["Authorization"] = auth_val
            response = self._session.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=data,
                timeout=30,
            )
        else:
            headers = {}
            if self._static_token:
                auth_val = f"{self._token_auth_prefix}{self._token_value}"
                headers["Authorization"] = auth_val
            response = self._session.request(
                method=method,
                url=url,
                params=params,
                data=data,
                files=files,
                headers=headers,
                timeout=30,
            )

        if response.status_code >= 400:
            raise frappe_error(response.status_code, self._redact(response.text))

        if response.status_code == 204 or not response.text.strip():
            return {"status": "success"}

        try:
            return response.json()
        except Exception:
            return {"status": "success", "text": response.text}
