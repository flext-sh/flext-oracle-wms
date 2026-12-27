"""Public Oracle WMS client projection contracts.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from tests import FlextOracleWmsApi, FlextOracleWmsSettings, c, config, m, tm, u


class TestsFlextOracleWmsWmsClient:
    """Observable client behavior exposed by the public API facade."""

    @staticmethod
    def test_client_sends_path_account_and_call_headers_on_the_wire() -> None:
        """A relative call reaches the configured instance with both header sets."""
        seen: list[tuple[str, str | None, str | None]] = []
        payload = b'{"ok":true}'

        class Handler(BaseHTTPRequestHandler):
            """Answer as the WMS instance."""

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

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            client = u.OracleWms.Client(
                settings=FlextOracleWmsSettings.model_validate({
                    "OracleWms": {
                        "base_url": f"http://127.0.0.1:{server.server_port}/wms",
                        "username": c.Tests.BASIC_USERNAME,
                        "password": c.Tests.BASIC_PASSWORD,
                    },
                }),
            )
            try:
                result = client.get("/probe", headers={"X-WMS-Scope": "request"})
            finally:
                client.stop()
                server.shutdown()

        tm.that(tm.ok(result).body, eq={"ok": True})
        tm.that(seen, eq=[("/wms/probe", f"Basic {c.Tests.BASIC_TOKEN}", "request")])

    @staticmethod
    def test_endpoint_catalog_projects_validated_config() -> None:
        """The public endpoint catalog is a typed projection of config."""
        endpoints = FlextOracleWmsApi.api_endpoints()
        configured = config.api_endpoints

        tm.that(tuple(endpoints), eq=tuple(configured))
        for name, expected in configured.items():
            observed = endpoints[name]
            tm.that(observed, is_=m.OracleWms.ApiEndpoint)
            tm.that(observed.name, eq=expected.name)
            tm.that(observed.method, eq=expected.method)
            tm.that(observed.path, eq=expected.path)
            tm.that(observed.version, eq=expected.version)
            tm.that(observed.category, eq=expected.category)
            tm.that(observed.description, eq=expected.description)
            tm.that(observed.since_version, eq=expected.since_version)
