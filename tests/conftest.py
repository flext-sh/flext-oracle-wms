"""Typed fixtures backed by the public Oracle WMS owners.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import pytest

from tests import FlextOracleWmsApi, FlextOracleWmsSettings, c, config, p, settings


@pytest.fixture(name="settings")
def deterministic_settings() -> FlextOracleWmsSettings:
    """Return deterministic BASIC-auth runtime settings for client contracts.

    Returns:
        The resulting ``FlextOracleWmsSettings``.

    """
    return FlextOracleWmsSettings.model_validate({
        "OracleWms": {
            "base_url": "https://test-wms.example.com",
            "timeout": 30.0,
            "username": "test_user",
            "password": c.Tests.BASIC_PASSWORD,
        },
    })


@pytest.fixture
def oracle_wms_settings() -> FlextOracleWmsSettings:
    """Return the public runtime settings singleton."""
    return settings


@pytest.fixture
def oracle_wms_config() -> p.OracleWms.Config:
    """Return the validated public business-rule configuration."""
    return config


@pytest.fixture
def oracle_wms_api(oracle_wms_settings: FlextOracleWmsSettings) -> FlextOracleWmsApi:
    """Return the real public composition root with injected settings."""
    return FlextOracleWmsApi(settings=oracle_wms_settings)
