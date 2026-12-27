"""Behavioral tests for Oracle WMS authentication.

Asserts the observable public contract of the Oracle WMS auth surface:
``m.OracleWms.AuthSettings`` (fields, defaults, ``normalized_method``,
``validate_business_rules``), the ``Authenticator`` (``call_headers`` returning
``r[T]``), and ``Client.from_auth_settings``.
No private attribute access, no patching of the unit under test.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

from tests import c, m, p, tm, u

# Method enum reused across cases.
_Method = c.OracleWms.OracleWMSAuthMethod


@pytest.mark.unit
class TestsFlextOracleWmsAuthentication:
    """Public-contract behavior of Oracle WMS authentication."""

    # ---- Auth method enum contract --------------------------------------

    @staticmethod
    @pytest.mark.parametrize(
        ("member", "expected_value"),
        [
            (_Method.BASIC, "basic"),
            (_Method.OAUTH2, "oauth2"),
            (_Method.API_KEY, "api_key"),
            (_Method.BEARER, "bearer"),
        ],
    )
    def test_auth_method_exposes_wire_value(
        member: c.OracleWms.OracleWMSAuthMethod,
        expected_value: str,
    ) -> None:
        """Each auth method serializes to its documented wire string."""
        tm.that(member.value, eq=expected_value)

    @staticmethod
    def test_auth_method_enumeration_is_complete() -> None:
        """Iterating the enum yields exactly the four supported methods."""
        tm.that(
            {member.value for member in _Method},
            eq={"basic", "oauth2", "api_key", "bearer"},
        )

    # ---- AuthSettings model contract ------------------------------------

    @staticmethod
    def test_defaults_produce_basic_method_and_documented_values() -> None:
        """A bare AuthSettings defaults to basic auth with documented values."""
        settings = m.OracleWms.AuthSettings()
        tm.that(settings.method, eq=_Method.BASIC)
        tm.that(settings.username, none=True)
        tm.that(settings.password, none=True)
        tm.that(settings.oauth2_scope, eq="wms.read wms.write")
        tm.that(settings.token_refresh_threshold, eq=300)

    @staticmethod
    def test_basic_settings_retain_supplied_credentials() -> None:
        """Basic credentials are exposed unchanged through public fields."""
        settings = m.OracleWms.AuthSettings(
            method=_Method.BASIC,
            username="test_user",
            password=c.Tests.BASIC_PASSWORD,
        )
        tm.that(settings.method, eq=_Method.BASIC)
        tm.that(settings.username, eq="test_user")
        tm.that(settings.password, eq=c.Tests.BASIC_PASSWORD)

    @staticmethod
    def test_oauth2_settings_retain_supplied_credentials() -> None:
        """OAuth2 credentials are exposed unchanged through public fields."""
        settings = m.OracleWms.AuthSettings(
            method=_Method.OAUTH2,
            oauth2_client_id="client_id_123",
            oauth2_client_secret=c.Tests.OAUTH_SECRET_NUMERIC,
        )
        tm.that(settings.method, eq=_Method.OAUTH2)
        tm.that(settings.oauth2_client_id, eq="client_id_123")
        tm.that(settings.oauth2_client_secret, eq=c.Tests.OAUTH_SECRET_NUMERIC)

    @staticmethod
    @pytest.mark.parametrize(
        ("supplied", "expected"),
        [
            (_Method.BASIC, "basic"),
            (" BASIC ", "basic"),
            (_Method.OAUTH2, "oauth2"),
            ("OAuth2", "oauth2"),
        ],
    )
    def test_normalized_method_is_canonical_lowercase(
        supplied: str,
        expected: str,
    ) -> None:
        """normalized_method canonicalizes casing and whitespace."""
        settings = m.OracleWms.AuthSettings(method=supplied)
        tm.that(settings.normalized_method, eq=expected)

    # ---- validate_business_rules contract -------------------------------

    @staticmethod
    def test_validate_business_rules_accepts_complete_basic() -> None:
        """Complete basic credentials validate successfully."""
        settings = m.OracleWms.AuthSettings(
            method=_Method.BASIC,
            username="test_user",
            password=c.Tests.BASIC_PASSWORD,
        )
        tm.that(
            u.OracleWms.validate_auth_settings(settings).unwrap() is True, truth=True
        )

    @staticmethod
    def test_validate_business_rules_accepts_complete_oauth2() -> None:
        """Complete OAuth2 credentials validate successfully."""
        settings = m.OracleWms.AuthSettings(
            method=_Method.OAUTH2,
            oauth2_client_id="id",
            oauth2_client_secret=c.Tests.GENERIC_SECRET,
        )
        tm.that(
            u.OracleWms.validate_auth_settings(settings).unwrap() is True, truth=True
        )

    @staticmethod
    @pytest.mark.parametrize(
        ("settings", "expected_fragment"),
        [
            (m.OracleWms.AuthSettings(method=_Method.BASIC), "username and password"),
            (
                m.OracleWms.AuthSettings(method=_Method.BASIC, username="only_user"),
                "username and password",
            ),
            (
                m.OracleWms.AuthSettings(method=_Method.OAUTH2),
                "client_id and client_secret",
            ),
            (
                m.OracleWms.AuthSettings(method=_Method.API_KEY),
                "unsupported auth method",
            ),
        ],
    )
    def test_validate_business_rules_reports_specific_failure(
        settings: p.OracleWms.AuthSettings,
        expected_fragment: str,
    ) -> None:
        """Incomplete/unsupported configs fail with an explanatory error."""
        result = u.OracleWms.validate_auth_settings(settings)
        error = tm.fail(result)
        tm.that(error.lower(), has=expected_fragment)

    # ---- Authenticator.call_headers contract ----------------------------

    @staticmethod
    def test_basic_account_becomes_the_authorization_header() -> None:
        """A complete account is presented as one Basic header."""
        settings = m.OracleWms.AuthSettings(
            method=_Method.BASIC,
            username=c.Tests.BASIC_USERNAME,
            password=c.Tests.BASIC_PASSWORD,
        )
        headers = tm.ok(u.OracleWms.Authenticator(settings).call_headers())
        tm.that(headers, eq={"Authorization": f"Basic {c.Tests.BASIC_TOKEN}"})

    @staticmethod
    @pytest.mark.parametrize(
        ("settings", "expected_error"),
        [
            (
                m.OracleWms.AuthSettings(method=_Method.BASIC),
                "Basic auth requires username and password",
            ),
            (
                m.OracleWms.AuthSettings(
                    method=_Method.BASIC,
                    username="with:colon",
                    password=c.Tests.BASIC_PASSWORD,
                ),
                "usernames cannot contain a colon",
            ),
            (
                m.OracleWms.AuthSettings(method=_Method.OAUTH2),
                "OAuth2 requires client_id and client_secret",
            ),
            (
                m.OracleWms.AuthSettings(
                    method=_Method.OAUTH2,
                    oauth2_client_id="id",
                    oauth2_client_secret=c.Tests.GENERIC_SECRET,
                ),
                "OAuth2 not configured",
            ),
            (
                m.OracleWms.AuthSettings(method=_Method.BEARER),
                "Unsupported auth method: bearer",
            ),
        ],
    )
    def test_an_account_that_cannot_be_presented_carries_the_reason(
        settings: p.OracleWms.AuthSettings,
        expected_error: str,
    ) -> None:
        """No header is built, and the failure says why."""
        result = u.OracleWms.Authenticator(settings).call_headers()
        tm.fail(result, has=expected_error)

    # ---- Client.from_auth_settings contract -----------------------------

    @staticmethod
    def test_client_builds_from_valid_basic_settings() -> None:
        """Valid basic settings produce a concrete Client instance."""
        settings = m.OracleWms.AuthSettings(
            method=_Method.BASIC,
            username="test_user",
            password=c.Tests.BASIC_PASSWORD,
        )
        result = u.OracleWms.Client.from_auth_settings(settings)
        tm.ok(result)
        tm.that(result.unwrap(), is_=u.OracleWms.Client)

    @staticmethod
    def test_client_rejects_invalid_basic_settings() -> None:
        """Basic settings missing credentials cannot build a client."""
        settings = m.OracleWms.AuthSettings(method=_Method.BASIC)
        result = u.OracleWms.Client.from_auth_settings(settings)
        tm.fail(result)
        tm.that(result.error, none=False)

    @staticmethod
    def test_client_rejects_non_basic_method() -> None:
        """Only basic auth is supported by the runtime client today."""
        settings = m.OracleWms.AuthSettings(
            method=_Method.OAUTH2,
            oauth2_client_id="id",
            oauth2_client_secret=c.Tests.GENERIC_SECRET,
        )
        result = u.OracleWms.Client.from_auth_settings(settings)
        error = tm.fail(result)
        tm.that(error.lower(), has="basic auth only")
