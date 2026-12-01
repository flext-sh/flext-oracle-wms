"""Config-domain protocols part (composed into ``p.OracleWms`` via MRO).

Structural, field-level protocols for the validated config domains — never
model classes, never ``Any``/``object``. No runtime project imports; importable
by ``c``/``t``/``p``/``m``/``u`` without creating a cycle (foundation purity).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    from flext_oracle_wms._protocols import FlextOracleWmsProtocolsDomain


class FlextOracleWmsProtocolsConfig:
    """Config-domain protocol namespace (structural types; no project imports)."""

    @runtime_checkable
    class Config(Protocol):
        """Structural surface of the ``config`` singleton (validated domains)."""

        @property
        def http(self) -> FlextOracleWmsProtocolsDomain.Http: ...
        @property
        def api(self) -> FlextOracleWmsProtocolsDomain.Api: ...
        @property
        def processing(self) -> FlextOracleWmsProtocolsDomain.Processing: ...
        @property
        def filtering(self) -> FlextOracleWmsProtocolsDomain.Filtering: ...
        @property
        def entities(self) -> FlextOracleWmsProtocolsDomain.Entities: ...
        @property
        def auth(self) -> FlextOracleWmsProtocolsDomain.Auth: ...
        @property
        def environments(self) -> FlextOracleWmsProtocolsDomain.Environments: ...
        @property
        def api_endpoints(
            self,
        ) -> Mapping[str, FlextOracleWmsProtocolsDomain.ApiEndpoint]: ...


__all__: list[str] = ["FlextOracleWmsProtocolsConfig"]
