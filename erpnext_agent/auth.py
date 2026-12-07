"""CONCEPT:EN-OS.identity.erpn Identity credentials loader and session manager."""

import logging

from scion_sdk.config import setting
from scion_sdk.httpsupport.auth import header_auth_from_settings
from scion_sdk.tls.profile import ResolvedTLSProfile
from scion_sdk.tls.resolve import resolve_tls_profile

from erpnext_agent.api_client import Api
from erpnext_agent.instances import PREFIX, instances

logger = logging.getLogger(__name__)


def get_client(
    instance: str | None = None,
    tls_profile: ResolvedTLSProfile | None = None,
) -> Api:
    """Get authenticated client for erpnext_agent.

    ``instance`` names one entry of ``ERPNEXT_INSTANCES`` and resolves through
    ``ConnectorInstances.client_for`` (CONN-ERPNEXT-AGENT-R014): each instance
    holds its own credential, access headers, site host and TLS profile, and
    every call builds a fresh client, so no session is shared between
    instances. Without an instance the default instance serves the call; an
    unknown name refuses with :class:`UnknownInstanceError`, which lists the
    served names only. A deployment with no map keeps its single-URL
    ``ERPNEXT_URL`` behaviour unchanged.
    """
    if instance is not None or setting(f"{PREFIX}_INSTANCES", ""):
        return instances().client_for(instance)

    base_url = setting("ERPNEXT_URL", "")
    token = setting("ERPNEXT_TOKEN", "")
    username = setting("ERPNEXT_AGENT_USERNAME", "")
    password = setting("ERPNEXT_AGENT_PASSWORD", "")
    if not base_url:
        raise RuntimeError("ERPNEXT_URL is required")

    return Api(
        base_url=base_url,
        token=token,
        username=username,
        password=password,
        tls_profile=tls_profile or resolve_tls_profile("erpnext_agent"),
        access_auth=header_auth_from_settings("ERPNEXT"),
        route_host=setting("ERPNEXT_ROUTE_HOST", "") or None,
    )
