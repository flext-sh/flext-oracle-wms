# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Oracle Wms. Constants package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_oracle_wms._constants.base import FlextOracleWmsConstantsBase
    from flext_oracle_wms._constants.values import FlextOracleWmsConstantsValues


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextOracleWmsConstantsBase": ".base",
    "FlextOracleWmsConstantsValues": ".values",
}
__all__ = ("FlextOracleWmsConstantsBase", "FlextOracleWmsConstantsValues")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
