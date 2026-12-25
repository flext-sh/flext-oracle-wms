"""Behavioral tests for the Oracle WMS runtime client.

Asserts the observable public contract: constructor settings resolution,
the ``r[bool]`` outcomes of the start/stop lifecycle, and the ``r[Client]``
outcomes of ``from_auth_settings`` across valid and invalid auth inputs.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

from tests import FlextOracleWmsSettings, c, m, tm, u


class TestsFlextOracleWmsClient:
    """Public-contract tests for ``u.OracleWms.Client``."""

    @pytest.fixture
    @staticmethod
    def settings() -> FlextOracleWmsSettings:
        """Deterministic runtime settings for a BASIC-auth client.

        Returns:
            The resulting ``FlextOracleWmsSettings``.

        """
        return FlextOracleWmsSettings.model_validate({
            "OracleWms": {
                "base_url": "https://test.wms.com",
                "username": "test_user",
                "password": c.Tests.TEST_PASS,
                "timeout": 30,
            },
        })

    # ---- constructor settings resolution -----------------------------------

    @staticmethod
    def test_constructor_honors_provided_settings(
        settings: FlextOracleWmsSettings,
    ) -> None:
        """The client exposes exactly the settings object it was built with."""
        client = u.OracleWms.Client(settings)

        tm.that(client.settings is settings, truth=True)
        tm.that(client.settings.OracleWms.base_url, eq="https://test.wms.com")
        tm.that(client.settings.OracleWms.username, eq="test_user")

    @staticmethod
    def test_constructor_preserves_custom_configuration_fields() -> None:
        """Custom configuration fields survive on the public settings state."""
        custom = FlextOracleWmsSettings.model_validate({
            "OracleWms": {
                "base_url": "https://custom.wms.com",
                "username": "custom_user",
                "password": c.Tests.CUSTOM_PASSWORD,
                "timeout": 60,
                "retry_attempts": 5,
            },
        })

        client = u.OracleWms.Client(custom)

        tm.that(client.settings.OracleWms.timeout, eq=pytest.approx(60.0))
        tm.that(client.settings.OracleWms.retry_attempts, eq=5)
        tm.that(client.settings.OracleWms.base_url, eq="https://custom.wms.com")

    @staticmethod
    def test_constructor_without_settings_yields_valid_settings() -> None:
        """Omitting settings resolves the global runtime settings contract."""
        FlextOracleWmsSettings.reset_for_testing()

        client = u.OracleWms.Client()

        tm.that(client.settings, is_=FlextOracleWmsSettings)
        tm.that(client.settings.OracleWms.base_url, truth=True)

    # ---- start/stop lifecycle ----------------------------------------------

    @staticmethod
    def test_start_returns_success(settings: FlextOracleWmsSettings) -> None:
        """``start`` reports a successful ``r[bool]`` carrying ``True``."""
        client = u.OracleWms.Client(settings)

        result = client.start()

        tm.ok(result)
        tm.ok(result.unwrap())

    @staticmethod
    def test_stop_returns_success(settings: FlextOracleWmsSettings) -> None:
        """``stop`` reports a successful ``r[bool]`` carrying ``True``."""
        client = u.OracleWms.Client(settings)

        result = client.stop()

        tm.ok(result)
        tm.ok(result.unwrap())

    @staticmethod
    def test_start_stop_lifecycle_is_idempotent(
        settings: FlextOracleWmsSettings,
    ) -> None:
        """Repeated start/stop cycles keep succeeding without error."""
        client = u.OracleWms.Client(settings)

        tm.ok(client.start())
        tm.ok(client.stop())
        tm.ok(client.start())
        tm.ok(client.stop())
        # A second stop with no live client still succeeds (idempotent release).
        tm.ok(client.stop())

    @staticmethod
    @pytest.mark.parametrize("verified", [True, False])
    def test_verify_ssl_of_the_settings_reaches_the_transport(
        monkeypatch: pytest.MonkeyPatch, *, verified: bool
    ) -> None:
        """Only a verified client reads the trust store, and its loss is a failure."""
        monkeypatch.setenv("SSL_CERT_FILE", "/nonexistent/trust.pem")
        client = u.OracleWms.Client(
            FlextOracleWmsSettings.model_validate({
                "OracleWms": {"base_url": "https://wms.test", "verify_ssl": verified}
            })
        )

        tm.that(client.start().success, eq=not verified)

    # ---- from_auth_settings contract ---------------------------------------

    @staticmethod
    def test_from_auth_settings_valid_basic_builds_client() -> None:
        """Valid BASIC auth settings produce a usable client honoring creds."""
        auth = m.OracleWms.AuthSettings(
            method="basic",
            username="alice",
            password=c.Tests.GENERIC_SECRET,
        )

        result = u.OracleWms.Client.from_auth_settings(auth)

        tm.ok(result)
        client = result.unwrap()
        tm.that(client, is_=u.OracleWms.Client)
        tm.that(client.settings.OracleWms.username, eq="alice")
        tm.that(client.settings.OracleWms.password, eq=c.Tests.GENERIC_SECRET)

    @staticmethod
    def test_from_auth_settings_basic_missing_credentials_fails() -> None:
        """BASIC auth without credentials fails business-rule validation."""
        auth = m.OracleWms.AuthSettings(method="basic")

        result = u.OracleWms.Client.from_auth_settings(auth)

        tm.fail(result)
        tm.that(result.error, none=False)
        tm.that(result.error, has="username and password")

    @staticmethod
    def test_from_auth_settings_oauth2_rejected_as_unsupported_runtime() -> None:
        """A validly-configured OAuth2 method is rejected: runtime is BASIC-only."""
        auth = m.OracleWms.AuthSettings(
            method="oauth2",
            oauth2_client_id="client-id",
            oauth2_client_secret=c.Tests.OAUTH_SECRET_DASHED,
        )

        result = u.OracleWms.Client.from_auth_settings(auth)

        tm.fail(result)
        tm.that(result.error, none=False)
        tm.that(result.error, has="BASIC auth only")

    @staticmethod
    def test_from_auth_settings_unknown_method_fails() -> None:
        """An unsupported auth method fails validation before client creation."""
        auth = m.OracleWms.AuthSettings(
            method="kerberos",
            username="bob",
            password=c.Tests.SHORT_PASSWORD,
        )

        result = u.OracleWms.Client.from_auth_settings(auth)

        tm.fail(result)
        tm.that(result.error, none=False)
        tm.that(result.error, has="Unsupported auth method")
