"""Named ERPNext instances served by one connector process.

CONN-ERPNEXT-AGENT-R014 (via SCION-CENTRALIZED-CAPABILITIES-R050): the
``ERPNEXT_INSTANCES`` setting is a JSON object mapping an instance name to one
object holding ``base_url``, an optional ``route_host`` (the site host sent as
the ``Host`` header), an optional ``access_headers`` map (header name to a
secret reference or literal) and an optional ``tls_profile_ref`` (a secret
reference holding a TLS profile). ``ERPNEXT_DEFAULT_INSTANCE`` names the
default instance; without it the first entry is the default.

``auth.get_client`` takes the instance name and resolves it through
``ConnectorInstances.client_for``; every build returns a fresh client, so no
session is shared between instances. With no map set the connector serves its
single-URL ``ERPNEXT_URL`` deployment as before and nodes stay untagged.
"""

from __future__ import annotations

from scion_sdk.config import setting
from scion_sdk.config.instances import ConnectorInstances
from scion_sdk.credentials.openbao import OpenBaoCredentialResolver
from scion_sdk.credentials.references import parse_secret_reference
from scion_sdk.credentials.resolver import (
    CompositeCredentialResolver,
    EnvironmentCredentialResolver,
)

from erpnext_agent.api_client import Api

#: The settings prefix of the connector's instance map.
PREFIX = "ERPNEXT"


def _openbao_resolver() -> OpenBaoCredentialResolver | None:
    """The OpenBao resolver from settings, or None when OpenBao is not set."""
    return OpenBaoCredentialResolver.from_settings()


def instances() -> ConnectorInstances:
    """The named instances of this process, read live from the settings.

    The map, the default and the single-URL fallback resolve per call, so a
    configuration change takes effect on the next client build without a
    restart. Access-header secret references resolve through
    :func:`_resolve_secret` at client build time.
    """
    return ConnectorInstances(
        PREFIX,
        client_cls=Api,
        resolver=_resolve_secret,
        namespace=PREFIX.lower(),
    )


def _resolve_secret(value: str) -> str:
    """Resolve one configured access-header value to the value sent on the wire.

    A literal passes through; an ``env://`` or ``openbao://`` secret reference
    resolves to its value and fails closed when unavailable.
    """
    if "://" not in value:
        return value
    reference = parse_secret_reference(value)
    resolvers: dict[str, object] = {"env": EnvironmentCredentialResolver()}
    openbao = _openbao_resolver()
    if openbao is not None:
        resolvers["openbao"] = openbao
    return CompositeCredentialResolver(resolvers).resolve(reference)


def effective_instance(instance: str | None) -> str | None:
    """The instance name a call resolves to, or None when no map is configured.

    With ``ERPNEXT_INSTANCES`` set, an omitted name resolves to the default
    instance so the knowledge-graph mirror tags every node with the site it
    came from. Without a map the connector serves its single-URL deployment
    and nodes stay untagged, exactly as before.
    """
    if not setting(f"{PREFIX}_INSTANCES", ""):
        return None
    resolved = instances()
    return resolved.default if instance is None else instance
