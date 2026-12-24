"""Behavioral unit tests for FlextOracleWmsApi (api module).

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import MutableMapping

import pytest
from flext_infra import FlextInfraTestRunner

from tests import FlextOracleWmsApi, FlextOracleWmsSettings, c, m, tm, u


class TestsFlextOracleWmsWmsApi:
    """Behavioral contract tests for the FlextOracleWmsApi public surface."""

    # ------------------------------------------------------------------
    # api_endpoints() published catalog contract
    # ------------------------------------------------------------------

    @staticmethod
    def test_api_endpoints_returns_typed_endpoint_mapping() -> None:
        """api_endpoints() publishes a non-empty name -> ApiEndpoint mapping."""
        endpoints = FlextOracleWmsApi.api_endpoints()

        tm.that(endpoints, truth=True, msg="expected a non-empty endpoint catalog")
        for name, endpoint in endpoints.items():
            tm.that(name, is_=str)
            tm.that(name, truth=True)
            tm.that(endpoint, is_=m.OracleWms.ApiEndpoint)
            tm.that(endpoint.name, eq=name)

    @staticmethod
    def test_api_endpoints_publishes_documented_test_endpoint() -> None:
        """The catalog exposes the documented 'test' probe endpoint verbatim."""
        endpoint = FlextOracleWmsApi.api_endpoints()["test"]

        tm.that(
            endpoint.model_dump(),
            eq={
                "name": "test",
                "method": "GET",
                "path": "/test/",
                "version": "v1",
                "category": "test",
                "description": endpoint.description,
                "since_version": "6.1",
            },
        )
        tm.that(endpoint.description, is_=str)

    @staticmethod
    def test_api_endpoints_returns_equivalent_snapshot_each_call() -> None:
        """Repeated calls yield equal catalogs (idempotent, no shared drift)."""
        first = FlextOracleWmsApi.api_endpoints()
        second = FlextOracleWmsApi.api_endpoints()

        tm.that(first.keys(), eq=second.keys())
        tm.that(
            all(first[k].model_dump() == second[k].model_dump() for k in first),
            truth=True,
        )

    # ------------------------------------------------------------------
    # m.OracleWms.ApiEndpoint model contract
    # ------------------------------------------------------------------

    @staticmethod
    def test_api_endpoint_round_trips_supplied_fields() -> None:
        """An ApiEndpoint preserves every field it was constructed with."""
        endpoint = m.OracleWms.ApiEndpoint(
            name="custom",
            method="POST",
            path="/custom/",
            version="v2",
            category="inventory",
            description="Custom endpoint",
            since_version="7.0",
        )

        tm.that(
            endpoint.model_dump(),
            eq={
                "name": "custom",
                "method": "POST",
                "path": "/custom/",
                "version": "v2",
                "category": "inventory",
                "description": "Custom endpoint",
                "since_version": "7.0",
            },
        )

    @staticmethod
    def test_api_endpoint_requires_declared_metadata() -> None:
        """Endpoint metadata is supplied by the catalog, not invented by the model."""
        with FlextInfraTestRunner.nodes.raises(m.ValidationError):
            m.OracleWms.ApiEndpoint.model_validate({
                "name": "x",
                "method": "GET",
                "path": "/x/",
                "version": "v1",
                "category": "test",
            })

    @staticmethod
    @pytest.mark.parametrize(
        "blank_field",
        ["name", "method", "path", "version", "category"],
    )
    def test_api_endpoint_rejects_blank_required_field(blank_field: str) -> None:
        """Each required identifier field must be non-empty (min_length=1)."""
        fields: MutableMapping[str, str] = {
            "name": "n",
            "method": "GET",
            "path": "/n/",
            "version": "v1",
            "category": "test",
            "description": "n endpoint",
            "since_version": c.OracleWms.WMS_API_BASELINE_VERSION,
        }
        fields[blank_field] = ""

        with FlextInfraTestRunner.nodes.raises(m.ValidationError):
            m.OracleWms.ApiEndpoint(**fields)

    # ------------------------------------------------------------------
    # create_oracle_wms_client() runtime client contract
    # ------------------------------------------------------------------

    @staticmethod
    def test_create_client_succeeds_for_basic_auth_with_credentials() -> None:
        """Valid BASIC credentials yield a success result carrying a Client."""
        result = FlextOracleWmsApi.create_oracle_wms_client(
            m.OracleWms.AuthSettings(
                username="test_user", password=c.Tests.BASIC_PASSWORD
            ),
        )

        tm.ok(result)
        tm.that(result.unwrap(), is_=u.OracleWms.Client)

    @staticmethod
    def test_create_client_fails_when_basic_credentials_incomplete() -> None:
        """BASIC auth without a password fails with the business-rule error."""
        result = FlextOracleWmsApi.create_oracle_wms_client(
            m.OracleWms.AuthSettings(username="only_user"),
        )

        tm.fail(result)
        tm.that(result.error, eq="Basic auth requires username and password")

    @staticmethod
    def test_create_client_rejects_unsupported_oauth2_method() -> None:
        """A valid OAuth2 config is refused: runtime supports BASIC auth only."""
        result = FlextOracleWmsApi.create_oracle_wms_client(
            m.OracleWms.AuthSettings(
                method="oauth2",
                oauth2_client_id="client",
                oauth2_client_secret=c.Tests.GENERIC_SECRET,
            ),
        )

        tm.fail(result)
        tm.that(result.error, none=False)
        tm.that(result.error, has="BASIC")

    # ------------------------------------------------------------------
    # execute() default readiness surface
    # ------------------------------------------------------------------

    @staticmethod
    def test_execute_signals_ready_with_success_true() -> None:
        """The default execute() surface reports readiness as ok(True)."""
        api = FlextOracleWmsApi(settings=FlextOracleWmsSettings.model_validate({}))

        result = api.execute()

        tm.ok(result)
        tm.ok(result.unwrap())
