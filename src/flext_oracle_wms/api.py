"""FLEXT Oracle WMS API module.

Provides the main FlextOracleWmsApi class following FLEXT standards
with proper inheritance levels.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Mapping
from typing import override

from flext_oracle_wms import FlextOracleWmsSettings, c, m, p, r, s, u


class FlextOracleWmsApi(s[bool]):
    """Thin facade for Oracle WMS operations with complete FLEXT integration.

    Integrates:
    - FlextBus: Event emission for WMS operations
    - FlextContainer: Dependency injection for WMS services
    - FlextContext: Operation context management
    - FlextCqrs: CQRS pattern for WMS commands/queries
    - FlextDispatcher: Message routing for WMS operations
    - FlextRegistry: Component registration for WMS plugins
    - `u.fetch_logger(...)` / `p.Logger`: Structured logging for WMS operations

    This facade provides easy access to all Oracle WMS functionality
    while maintaining clean separation between business logic and infrastructure.
    """

    def __init__(self, settings: FlextOracleWmsSettings | None = None) -> None:
        """Initialize Oracle WMS facade with FLEXT integration.

        Args:
            settings: Oracle WMS settings; defaults to validated globals.

        """
        super().__init__()
        self._client = u.OracleWms.Client(settings=settings)

    @override
    def execute(self) -> p.Result[bool]:
        """Execute Oracle WMS operations.

        Default execute surface signals readiness; consumers call the
        domain-specific methods (``fetch_settings``, ``call_endpoint``, …)
        for real work. Returning ``r[bool].ok(value=True)=True)`` matches the
        ``s[bool]`` type parameter.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return r[bool].ok(value=True)

    @staticmethod
    def api_endpoints() -> Mapping[str, m.OracleWms.ApiEndpoint]:
        """Return Oracle WMS API endpoint models from canonical constants."""
        return {
            name: m.OracleWms.ApiEndpoint.model_validate(payload)
            for name, payload in c.OracleWms.API_ENDPOINTS.items()
        }

    @staticmethod
    def create_flext_http_client(
        base_url: str,
        timeout: float = 30.0,
        headers: Mapping[str, str] | None = None,
        *,
        verify_ssl: bool = True,
    ) -> u.OracleWms.HttpClient:
        """Create FlextHttpClient instance.

        Args:
            base_url: Base URL of the WMS REST API.
            timeout: Request timeout in seconds.
            headers: Optional default request headers.
            verify_ssl: Whether to verify TLS certificates.

        Returns:
            The resulting ``u.OracleWms.HttpClient``.

        """
        return u.OracleWms.HttpClient(
            base_url=base_url,
            timeout=timeout,
            headers=headers,
            verify_ssl=verify_ssl,
        )

    @staticmethod
    def create_oracle_wms_client(
        settings: p.OracleWms.AuthSettings,
    ) -> p.Result[u.OracleWms.Client]:
        """Create a runtime Oracle WMS client from auth settings.

        Args:
            settings: Auth settings describing the WMS environment.

        Returns:
            The resulting ``p.Result[u.OracleWms.Client]``.

        """
        result: p.Result[u.OracleWms.Client] = u.OracleWms.Client.from_auth_settings(
            settings,
        )
        return result


oracle_wms: FlextOracleWmsApi
"""The process-wide oracle_wms facade singleton; resolved on first read."""


def __getattr__(name: str) -> FlextOracleWmsApi:
    """Resolve the oracle_wms singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "oracle_wms":
        return FlextOracleWmsApi.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextOracleWmsApi", "oracle_wms"]
