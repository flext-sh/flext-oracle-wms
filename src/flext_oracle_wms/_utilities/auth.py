"""Oracle WMS Authentication utilities.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping

from flext_api import r, u

from flext_oracle_wms import c, p


class FlextOracleWmsUtilitiesAuth:
    """Authentication utilities for Oracle WMS -- u.OracleWms.Auth.*."""

    @staticmethod
    def validate_auth_settings(
        auth_settings: p.OracleWms.AuthSettings,
    ) -> p.Result[bool]:
        """Validate Oracle WMS authentication configuration business rules.

        Args:
            auth_settings: Auth settings to validate.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        # NOTE (multi-agent): U17 — business validation lives in u.*, not on the
        # model (declaration layer). Moved verbatim from m.OracleWms.AuthSettings.
        basic_method = str(c.OracleWms.OracleWMSAuthMethod.BASIC)
        oauth2_method = str(c.OracleWms.OracleWMSAuthMethod.OAUTH2)
        if auth_settings.normalized_method == basic_method:
            if not auth_settings.username or not auth_settings.password:
                return r[bool].fail("Basic auth requires username and password")
            return r[bool].ok(value=True)
        if auth_settings.normalized_method == oauth2_method:
            if (
                not auth_settings.oauth2_client_id
                or not auth_settings.oauth2_client_secret
            ):
                return r[bool].fail("OAuth2 requires client_id and client_secret")
            return r[bool].ok(value=True)
        return r[bool].fail(f"Unsupported auth method: {auth_settings.method}")

    class Authenticator:
        """Basic credential of one WMS account; satisfies ``p.Api.CallCredentials``."""

        def __init__(self, settings: p.OracleWms.AuthSettings) -> None:
            """Keep the account to present.

            Args:
                settings: Method and account of the WMS environment.

            """
            self._settings = settings

        def call_headers(self) -> p.Result[Mapping[str, str]]:
            """Build the ``Authorization`` header of one call.

            Returns:
                The header, or the reason why the account cannot be presented.

            """
            settings = self._settings
            if settings.normalized_method == str(
                c.OracleWms.OracleWMSAuthMethod.OAUTH2
            ):
                return r[Mapping[str, str]].fail("OAuth2 not configured")
            return (
                FlextOracleWmsUtilitiesAuth
                .validate_auth_settings(settings)
                .flat_map(
                    lambda _: u.try_(
                        lambda: u.Api.basic_authorization(
                            settings.username or "", settings.password or ""
                        ),
                        catch=ValueError,
                    )
                )
                .map(lambda header: {c.Api.HEADER_AUTHORIZATION: header})
            )


__all__: list[str] = ["FlextOracleWmsUtilitiesAuth"]
