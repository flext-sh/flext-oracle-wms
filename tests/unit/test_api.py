"""Behavioral unit tests for FlextOracleWmsApi (api.py facade).

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import socket
import time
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
    def test_the_account_goes_only_to_the_configured_instance() -> None:
        """The account reaches the WMS host and never another origin."""
        seen: list[tuple[str, str | None]] = []
        payload = b'{"entities":["company"]}'

        class Handler(BaseHTTPRequestHandler):
            """Serve the native HTTP transport fixture."""

            def do_GET(self) -> None:
                """Record request metadata and return a JSON response."""
                seen.append((self.path, self.headers.get("Authorization")))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        host = "127.0.0.1"
        with (
            ThreadingHTTPServer((host, 0), Handler) as server,
            ThreadingHTTPServer((host, 0), Handler) as other,
        ):
            for peer in (server, other):
                Thread(target=peer.serve_forever, daemon=True).start()
            client = u.OracleWms.Client(
                FlextOracleWmsSettings.model_validate({
                    "OracleWms": {
                        "base_url": f"http://{host}:{server.server_port}/wms",
                        "username": "test_user",
                        "password": c.Tests.BASIC_PASSWORD,
                        "timeout": 5.5,
                    },
                })
            )
            try:
                tm.ok(client.start())
                entities = client.discover_entities()
                tm.ok(client.get(f"http://{host}:{other.server_port}/link"))
                tm.ok(client.stop())
            finally:
                server.shutdown()
                other.shutdown()

        tm.ok(entities, eq=["company"])
        tm.that(
            seen,
            eq=[("/wms/entities", f"Basic {c.Tests.BASIC_TOKEN}"), ("/link", None)],
        )

    @staticmethod
    @pytest.mark.slow
    def test_a_fractional_timeout_reaches_the_transport() -> None:
        """A silent instance is given up after the declared fraction of a second."""
        with socket.create_server(("127.0.0.1", 0)) as silent:
            client = u.OracleWms.Client(
                FlextOracleWmsSettings.model_validate({
                    "OracleWms": {
                        "base_url": f"http://127.0.0.1:{silent.getsockname()[1]}",
                        "timeout": 0.2,
                    },
                })
            )
            started = time.monotonic()
            tm.fail(client.health_check())
            tm.that(time.monotonic() - started, lt=0.9)
