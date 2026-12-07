"""Oracle WMS Client utilities.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from flext_api import FlextApi, FlextApiSettings, p, r, t, u

from flext_oracle_wms import p as wms_p
from flext_oracle_wms._settings import FlextOracleWmsSettings
from flext_oracle_wms._utilities.auth import FlextOracleWmsUtilitiesAuth
from flext_oracle_wms.constants import c
from flext_oracle_wms.models import m


class FlextOracleWmsUtilitiesClient:
    """Client utilities for Oracle WMS -- u.OracleWms.Client.*."""

    class Client:
        """Oracle WMS client with strict request/response typing."""

        def __init__(self, settings: FlextOracleWmsSettings | None = None) -> None:
            """Initialize client with strict settings resolution."""
            # NOTE (multi-agent): mro-idb4.7/mro-rn88 — resolve+retain the injected
            # settings (DI, canonical `or fetch_global()`); never read a bare flext_api
            # global. All project fields are namespaced under `.OracleWms.*`. The
            # resolved settings are exposed on the public `settings` attribute —
            # that is the documented client contract asserted by tests.
            self.settings: FlextOracleWmsSettings = (
                settings or FlextOracleWmsSettings.fetch_global()
            )
            default_headers = self._build_default_headers(self.settings)
            self._api_config = FlextApiSettings.model_validate({
                "Api": {
                    "base_url": self.settings.OracleWms.base_url,
                    "timeout": int(self.settings.OracleWms.timeout),
                    "default_headers": default_headers,
                },
            })
            self._client: FlextApi | None = self._create_api_client()
            self._discovered_entities: Sequence[str] = []
            self._started = False

        @classmethod
        def from_auth_settings(
            cls,
            auth_settings: wms_p.OracleWms.AuthSettings,
        ) -> p.Result[FlextOracleWmsUtilitiesClient.Client]:
            """Create a concrete client by merging auth and runtime WMS settings.

            Args:
                auth_settings: Auth settings describing the WMS environment.

            Returns:
                The resulting ``p.Result[FlextOracleWmsUtilitiesClient.Client]``.

            """
            validation_result = FlextOracleWmsUtilitiesAuth.validate_auth_settings(
                auth_settings,
            )
            if validation_result.failure:
                return r[FlextOracleWmsUtilitiesClient.Client].from_failure(
                    validation_result,
                )
            basic_method = str(c.OracleWms.OracleWMSAuthMethod.BASIC)
            if auth_settings.normalized_method != basic_method:
                return r[FlextOracleWmsUtilitiesClient.Client].fail(
                    "Oracle WMS runtime client currently supports BASIC auth only",
                )
            # NOTE (multi-agent): clone() keeps the flext-core singleton intact
            # (isolated copy + re-validation); nested namespace overrides merge
            # onto the current `.OracleWms.*` state — never construct settings
            # directly (that would seize the global singleton).
            base_settings = FlextOracleWmsSettings.fetch_global()
            resolved_settings = base_settings.clone(
                OracleWms={
                    "username": auth_settings.username
                    or base_settings.OracleWms.username,
                    "password": auth_settings.password
                    or base_settings.OracleWms.password,
                    "auth_method": auth_settings.normalized_method,
                },
            )
            return r[FlextOracleWmsUtilitiesClient.Client].ok(cls(resolved_settings))

        @staticmethod
        def _build_default_headers(
            settings: FlextOracleWmsSettings,
        ) -> Mapping[str, str]:
            """Build default request headers from Oracle WMS auth settings.

            Returns:
                The resulting ``Mapping[str, str]``.

            Raises:
                ValueError: If ``auth_headers.failure``.

            """
            wms = settings.OracleWms
            if not wms.username and not wms.password:
                return {}
            resolved_method = wms.auth_method.strip().lower()
            auth_settings = m.OracleWms.AuthSettings(
                method=resolved_method,
                username=wms.username or None,
                password=wms.password or None,
            )
            authenticator = FlextOracleWmsUtilitiesAuth.Authenticator(auth_settings)
            auth_headers = authenticator.get_auth_headers()
            if auth_headers.failure:
                error_message = auth_headers.error or "Invalid Oracle WMS credentials"
                raise ValueError(error_message)
            return auth_headers.value

        def _create_api_client(self) -> FlextApi:
            """Create a configured API client for Oracle WMS requests.

            Returns:
                The resulting ``FlextApi``.

            """
            return FlextApi(runtime_settings=self._api_config)

        @staticmethod
        def _decode_response_model[T: p.BaseModel](
            payload: t.Api.ResponseBody | t.JsonValue,
            model_type: type[T],
        ) -> p.Result[T]:
            if isinstance(payload, dict):
                return u.try_(
                    lambda: model_type.model_validate(payload),
                    catch=c.ValidationError,
                ).map_error(lambda exc: f"Invalid response payload: {exc}")
            if isinstance(payload, str):
                return u.try_(
                    lambda: model_type.model_validate_json(payload),
                    catch=c.ValidationError,
                ).map_error(lambda exc: f"Invalid JSON payload: {exc}")
            if isinstance(payload, bytes):
                return u.try_(
                    lambda: model_type.model_validate_json(payload),
                    catch=c.ValidationError,
                ).map_error(lambda exc: f"Invalid JSON payload: {exc}")
            if payload is None:
                return r[T].fail("Empty response payload")
            return r[T].fail("Unsupported response type")

        def call_api(
            self,
            api_name: str,
            *,
            headers: Mapping[str, str] | None = None,
            params: t.Api.WebParams | None = None,
        ) -> p.Result[p.Api.HttpResponse]:
            """Call a specific Oracle WMS API.

            Args:
                api_name: Registered API name appended to ``/api/``.
                headers: Optional per-request headers.
                params: Optional query parameters.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            return self.get(f"/api/{api_name}", headers=headers, params=params)

        def create_lpn(self, lpn_nbr: str, qty: int) -> p.Result[p.Api.HttpResponse]:
            """Create an LPN (License Plate Number).

            Args:
                lpn_nbr: License plate number to create.
                qty: Quantity assigned to the LPN.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            payload: t.Api.RequestBody = {"lpn_nbr": lpn_nbr, "qty": qty}
            return self.post("/lpn", body=payload)

        def delete(
            self,
            path: str,
            *,
            headers: Mapping[str, str] | None = None,
        ) -> p.Result[p.Api.HttpResponse]:
            """Make a DELETE request to the Oracle WMS API.

            Args:
                path: Request path relative to the configured base URL.
                headers: Optional per-request headers.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            return self._request(c.Api.Method.DELETE, path, headers=headers)

        def discover_entities(self) -> p.Result[Sequence[str]]:
            """Discover available Oracle WMS entities.

            Returns:
                The resulting ``p.Result[Sequence[str]]``.

            """
            result = self.get("/entities")
            if result.failure:
                return r[Sequence[str]].fail(result.error)
            payload_result = self._decode_response_model(
                result.value.body,
                m.OracleWms.EntitiesResponse,
            )
            if payload_result.failure:
                return r[Sequence[str]].fail(payload_result.error)
            self._discovered_entities = payload_result.value.entities
            return r[Sequence[str]].ok(payload_result.value.entities)

        def get(
            self,
            path: str,
            *,
            headers: Mapping[str, str] | None = None,
            params: t.Api.WebParams | None = None,
        ) -> p.Result[p.Api.HttpResponse]:
            """Make a GET request to the Oracle WMS API.

            Args:
                path: Request path relative to the configured base URL.
                headers: Optional per-request headers.
                params: Optional query parameters.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            return self._request(c.Api.Method.GET, path, headers=headers, params=params)

        def get_apis_by_category(
            self,
            category: str,
        ) -> p.Result[Sequence[Mapping[str, str]]]:
            """Get Oracle WMS APIs by category.

            Args:
                category: API category name to filter by.

            Returns:
                The resulting ``p.Result[Sequence[Mapping[str, str]]]``.

            """
            result = self.get(f"/apis/category/{category}")
            if result.failure:
                return r[Sequence[Mapping[str, str]]].fail(result.error)
            payload_result = self._decode_response_model(
                result.value.body,
                m.OracleWms.ApiCategoryResponse,
            )
            if payload_result.failure:
                return r[Sequence[Mapping[str, str]]].fail(payload_result.error)
            return r[Sequence[Mapping[str, str]]].ok(payload_result.value.apis)

        def fetch_entity_data(
            self,
            entity_name: str,
            limit: int | None = None,
            filters: t.ConfigurationMapping | None = None,
        ) -> p.Result[Sequence[Mapping[str, str]]]:
            """Get data for a specific Oracle WMS entity.

            Args:
                entity_name: Name of the entity to fetch.
                limit: Optional maximum number of records to return.
                filters: Optional field filters applied as query parameters.

            Returns:
                The resulting ``p.Result[Sequence[Mapping[str, str]]]``.

            """
            params_dict: t.MutableStrMapping = {}
            if limit is not None:
                params_dict["limit"] = str(limit)
            if filters:
                params_dict.update({key: str(value) for key, value in filters.items()})
            params: t.Api.WebParams = params_dict
            result = self.get(f"/entities/{entity_name}", params=params)
            if result.failure:
                return r[Sequence[Mapping[str, str]]].fail(result.error)
            payload_result = self._decode_response_model(
                result.value.body,
                m.OracleWms.EntityDataResponse,
            )
            if payload_result.failure:
                return r[Sequence[Mapping[str, str]]].fail(payload_result.error)
            return r[Sequence[Mapping[str, str]]].ok(payload_result.value.data)

        def health_check(self) -> p.Result[p.Api.HttpResponse]:
            """Check Oracle WMS API health.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            return self.get("/health")

        def post(
            self,
            path: str,
            *,
            headers: Mapping[str, str] | None = None,
            body: t.Api.RequestBody | None = None,
        ) -> p.Result[p.Api.HttpResponse]:
            """Make a POST request to the Oracle WMS API.

            Args:
                path: Request path relative to the configured base URL.
                headers: Optional per-request headers.
                body: Optional JSON request body.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            return self._request(c.Api.Method.POST, path, headers=headers, body=body)

        def put(
            self,
            path: str,
            *,
            headers: Mapping[str, str] | None = None,
            body: t.Api.RequestBody | None = None,
        ) -> p.Result[p.Api.HttpResponse]:
            """Make a PUT request to the Oracle WMS API.

            Args:
                path: Request path relative to the configured base URL.
                headers: Optional per-request headers.
                body: Optional JSON request body.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            return self._request(c.Api.Method.PUT, path, headers=headers, body=body)

        def start(self) -> p.Result[bool]:
            """Start the Oracle WMS client after validating runtime settings.

            Returns:
                The resulting ``p.Result[bool]``.

            """
            if self._client is None:
                self._client = self._create_api_client()
            self._started = True
            return r[bool].ok(value=True)

        def stop(self) -> p.Result[bool]:
            """Stop the Oracle WMS client and release the delegated API client.

            Returns:
                The resulting ``p.Result[bool]``.

            """
            if self._client is not None:
                close_fn = getattr(self._client, "close", None)
                if callable(close_fn):
                    _ = close_fn()
                self._client = None
            self._started = False
            return r[bool].ok(value=True)

        def update_oblpn_tracking_number(
            self,
            oblpn_id: str,
            tracking_number: str,
        ) -> p.Result[p.Api.HttpResponse]:
            """Update the tracking number of an outbound LPN.

            Args:
                oblpn_id: Identifier of the outbound LPN.
                tracking_number: Tracking number to assign.

            Returns:
                The resulting ``p.Result[p.Api.HttpResponse]``.

            """
            payload: t.Api.RequestBody = {"tracking_number": tracking_number}
            return self.put(f"/oblpn/{oblpn_id}/tracking", body=payload)

        def _request(
            self,
            method: str,
            path: str,
            *,
            headers: Mapping[str, str] | None = None,
            params: t.Api.WebParams | None = None,
            body: t.Api.RequestBody | None = None,
        ) -> p.Result[p.Api.HttpResponse]:
            if self._client is None:
                self._client = self._create_api_client()
            request_headers: t.MutableStrMapping = {}
            if headers is not None:
                request_headers.update(headers)
            request = m.Api.HttpRequest.model_validate({
                "method": method,
                "url": path,
                "timeout": self.settings.OracleWms.timeout,
                "headers": request_headers,
                "query_params": params or {},
                "body": body or {},
            })
            result = self._client.request(request)
            if result.failure:
                return r[p.Api.HttpResponse].fail(
                    f"{method} {path} failed: {result.error}",
                )
            response = result.value
            if response.status_code >= c.OracleWms.HTTP_BAD_REQUEST_THRESHOLD:
                return r[p.Api.HttpResponse].fail(
                    f"{method} {path} returned HTTP {response.status_code}",
                )
            return r[p.Api.HttpResponse].ok(response)


__all__: list[str] = ["FlextOracleWmsUtilitiesClient"]
