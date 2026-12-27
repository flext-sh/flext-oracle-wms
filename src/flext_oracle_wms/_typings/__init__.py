# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Oracle Wms. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_oracle_wms._typings.domain import FlextOracleWmsTypesDomain


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextOracleWmsTypesDomain": ".domain",
}
__all__ = ("FlextOracleWmsTypesDomain",)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
