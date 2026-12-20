"""Oracle WMS runtime settings.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli import FlextCliSettings, m
from flext_core import FlextSettingsConfig


class FlextOracleWmsSettings(FlextCliSettings):
    """Runtime settings for Oracle WMS client.

    Project-scoped scalars live under the nested ``OracleWms`` namespace group;
    universal fields (``debug``, ``trace``, ``log_level``, ``timezone``,
    ``async_logging``) are inherited from ``FlextSettings`` via MRO and are not
    redeclared here.
    """

    model_config = FlextSettingsConfig.SettingsConfigDict(
        env_prefix="FLEXT_ORACLE_WMS_",
        env_nested_delimiter="__",
        extra="ignore",
    )

    class OracleWmsSettings(m.BaseModel):
        """Oracle WMS connection and runtime scalar settings."""

        base_url: str = "http://localhost:8080"
        timeout: float = 30.0
        username: str = ""
        password: str = ""
        retry_attempts: int = 3
        api_version: str = "LGF_V10"
        auth_method: str = "basic"
        verify_ssl: bool = True
        enable_logging: bool = False
        connection_pool_size: int = 10
        cache_duration: int = 300

    OracleWms: OracleWmsSettings = m.Field(
        default_factory=OracleWmsSettings,
        description="Oracle WMS connection and runtime scalar settings.",
    )


settings: FlextOracleWmsSettings
"""The process-wide validated settings singleton; resolved on first read."""


def __getattr__(name: str) -> FlextOracleWmsSettings:
    """Resolve the settings singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "settings":
        return FlextOracleWmsSettings.fetch_global()
    raise AttributeError(name)


__all__ = ["FlextOracleWmsSettings", "settings"]
