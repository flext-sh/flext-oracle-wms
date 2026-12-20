"""Behavioral unit tests for FlextOracleWmsApi (api.py facade).

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest

from tests import FlextOracleWmsApi, FlextOracleWmsSettings, c, m, tm, u


class TestsFlextOracleWmsApi:
    """Behavioral contract tests for the FlextOracleWmsApi facade."""

    @pytest.fixture
    @staticmethod
    def api() -> FlextOracleWmsApi:
        """Return a facade built from explicit settings (no global lookup)."""
        return FlextOracleWmsApi(
            settings=FlextOracleWmsSettings.model_validate({
                "OracleWms": {
                    "base_url": "http://wms.example",
                    "username": c.ContextScope.USER,
                    "password": c.Tests.GENERIC_SECRET,
                },
            }),
        )

    @staticmethod
    def test_execute_returns_ready_success(api: FlextOracleWmsApi) -> None:
        """execute() signals readiness as a successful r[bool] carrying True."""
        result = api.execute()

        tm.ok(result)
        tm.ok(result.unwrap())

    @staticmethod
    def test_execute_is_idempotent(api: FlextOracleWmsApi) -> None:
        """Repeated execute() calls yield the same successful readiness value."""
        first = api.execute()
        second = api.execute()

        tm.ok(first)
        tm.ok(second)
        tm.that(first.unwrap(), eq=second.unwrap())

    @staticmethod
    def test_api_endpoints_keys_match_canonical_constants() -> None:
        """api_endpoints() exposes exactly the canonical endpoint names."""
        endpoints = FlextOracleWmsApi.api_endpoints()

        tm.that(set(endpoints), eq=set(c.OracleWms.API_ENDPOINTS))

    @staticmethod
    def test_api_endpoints_returns_validated_models() -> None:
        """Each endpoint is an ApiEndpoint model whose name matches its key."""
        endpoints = FlextOracleWmsApi.api_endpoints()

        for name, endpoint in endpoints.items():
            tm.that(endpoint, is_=m.OracleWms.ApiEndpoint)
            tm.that(endpoint.name, eq=name)
            tm.that(endpoint.path, truth=True)
            tm.that(endpoint.method, truth=True)

    @staticmethod
    @pytest.mark.parametrize(
        ("base_url", "timeout", "verify_ssl"),
        [("http://wms.example", 30.0, True), ("https://secure.wms", 5.5, False)],
    )
    def test_create_flext_http_client_honors_arguments(
        base_url: str,
        timeout: float,
        *,
        verify_ssl: bool,
    ) -> None:
        """create_flext_http_client builds a client reflecting given config."""
        client = FlextOracleWmsApi.create_flext_http_client(
            base_url,
            timeout=timeout,
            verify_ssl=verify_ssl,
        )

        tm.that(client, is_=u.OracleWms.HttpClient)
        tm.that(client.base_url, eq=base_url)
        tm.that(client.timeout, eq=timeout)

    @staticmethod
    def test_create_oracle_wms_client_succeeds_from_auth_settings() -> None:
        """create_oracle_wms_client returns a successful client result."""
        auth = m.OracleWms.AuthSettings(
            username=c.ContextScope.USER, password=c.Tests.GENERIC_SECRET
        )

        result = FlextOracleWmsApi.create_oracle_wms_client(auth)

        tm.ok(result)
        tm.that(result.unwrap(), is_=u.OracleWms.Client)

    @staticmethod
    @pytest.mark.slow
    def test_http_factory_preserves_request_url_and_headers_on_the_wire() -> None:
        """The public factory sends configured headers through native HTTP."""
        seen: list[tuple[str, str | None, str | None]] = []
        payload = b'{"ok":true}'

        class Handler(BaseHTTPRequestHandler):
            """Serve the native HTTP transport fixture."""

            def do_GET(self) -> None:
                """Record request metadata and return a JSON response."""
                seen.append((
                    self.path,
                    self.headers.get("Authorization"),
                    self.headers.get("X-WMS-Scope"),
                ))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        host = "127.0.0.1"
        authorization = f"Bearer {c.Tests.GENERIC_SECRET}"
        with ThreadingHTTPServer((host, 0), Handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with FlextOracleWmsApi.create_flext_http_client(
                    f"http://{host}:{server.server_port}/wms",
                    timeout=5.5,
                    headers={
                        "Authorization": authorization,
                        "X-WMS-Scope": "default",
                    },
                ) as client:
                    result = client.get(
                        "probe",
                        headers={"X-WMS-Scope": "request"},
                    )
            finally:
                server.shutdown()
                thread.join()

        tm.ok(result)
        tm.that(result.unwrap(), eq={"ok": True})
        tm.that(seen, eq=[("/wms/probe", authorization, "request")])
