"""What ERPNext provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="ERPNext",
    dashboard=DashboardCard(widget_type="erpnext", name="ERPNext", category="Business", icon="building-2", env_prefix="ERPNEXT"),
)
