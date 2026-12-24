# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Oracle Wms. Protocols package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_oracle_wms._protocols.config import FlextOracleWmsProtocolsConfig
    from flext_oracle_wms._protocols.domain import FlextOracleWmsProtocolsDomain


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextOracleWmsProtocolsConfig": ".config",
    "FlextOracleWmsProtocolsDomain": ".domain",
}
__all__ = ("FlextOracleWmsProtocolsConfig", "FlextOracleWmsProtocolsDomain")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
