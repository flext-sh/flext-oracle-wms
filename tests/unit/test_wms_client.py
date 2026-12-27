"""Public Oracle WMS client projection contracts.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from ssl import PROTOCOL_TLS_SERVER, SSLContext
from threading import Event, Thread

import pytest

from tests import FlextOracleWmsApi, FlextOracleWmsSettings, c, config, m, t, tm, u

type _Seen = list[tuple[str, str | None, str | None]]


class TestsFlextOracleWmsWmsClient:
    """Observable client behavior exposed by the public API facade."""

    @staticmethod
    @contextmanager
    def _peer(
        seen: _Seen, *, tls: SSLContext | None = None, hold: Event | None = None
    ) -> Generator[str]:
        """Serve a loopback peer that records the path and headers of each call.

        Yields:
            The base URL of the peer.

        """
        payload = b'{"ok":true}'

        class Handler(BaseHTTPRequestHandler):
            """Answer every GET with one JSON object."""

            def do_GET(self) -> None:
                """Record request metadata and return a JSON response."""
                seen.append((
                    self.path,
                    self.headers.get("Authorization"),
                    self.headers.get("X-WMS-Scope"),
                ))
                if hold is not None:
                    hold.wait(10)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            if tls is not None:
                server.socket = tls.wrap_socket(server.socket, server_side=True)
            # The default poll makes every shutdown wait up to half a second.
            thread = Thread(target=server.serve_forever, args=(0.01,), daemon=True)
            thread.start()
            scheme = "http" if tls is None else "https"
            try:
                yield f"{scheme}://127.0.0.1:{server.server_port}"
            finally:
                if hold is not None:
                    hold.set()
                server.shutdown()
                thread.join()

    @staticmethod
    def _client(base_url: str, **overrides: t.Scalar) -> u.OracleWms.Client:
        """Build a client of ``base_url`` with the canonical account.

        Returns:
            The client under test.

        """
        return u.OracleWms.Client(
            settings=FlextOracleWmsSettings.model_validate({
                "OracleWms": {
                    "base_url": base_url,
                    "username": c.Tests.BASIC_USERNAME,
                    "password": c.Tests.BASIC_PASSWORD,
                    **overrides,
                },
            }),
        )

    @staticmethod
    def _self_signed(directory: Path) -> SSLContext:
        """Build the TLS context of a peer that no authority signed.

        Returns:
            The server context with its new certificate loaded.

        """
        key, certificate = directory / "peer.pem", directory / "cert.pem"
        tm.ok(
            u.Cli.run([
                "openssl",
                "req",
                "-x509",
                "-nodes",
                "-newkey",
                "ec",
                "-pkeyopt",
                "ec_paramgen_curve:prime256v1",
                "-days",
                "1",
                "-subj",
                "/CN=127.0.0.1",
                "-keyout",
                str(key),
                "-out",
                str(certificate),
            ])
        )
        tls = SSLContext(PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(certificate, key)
        return tls

    def test_the_account_reaches_only_the_configured_instance(self) -> None:
        """The WMS origin gets the account; another origin gets the call without it."""
        instance: _Seen = []
        other: _Seen = []
        headers = {"X-WMS-Scope": "request"}
        with self._peer(instance) as base_url, self._peer(other) as other_url:
            client = self._client(f"{base_url}/wms")
            result = client.get("/probe", headers=headers)
            tm.ok(client.get(f"{other_url}/elsewhere", headers=headers))
            client.stop()

        tm.that(tm.ok(result).body, eq={"ok": True})
        tm.that(
            instance, eq=[("/wms/probe", f"Basic {c.Tests.BASIC_TOKEN}", "request")]
        )
        tm.that(other, eq=[("/elsewhere", None, "request")])

    def test_an_incomplete_account_fails_the_call_before_the_wire(self) -> None:
        """An account without password is never sent, not even as an anonymous call."""
        seen: _Seen = []
        with self._peer(seen) as base_url:
            result = self._client(base_url, password="").get("/probe")

        tm.fail(result, has="Basic auth requires username and password")
        tm.that(seen, eq=[])

    def test_a_fractional_timeout_ends_a_slow_call(self) -> None:
        """A timeout below one second is kept whole and ends the call."""
        seen: _Seen = []
        with self._peer(seen, hold=Event()) as base_url:
            result = self._client(base_url, timeout=0.2).get("/probe")

        tm.fail(result, has="timed out")
        tm.that([path for path, _, _ in seen], eq=["/probe"])

    @pytest.mark.parametrize("verify", [True, False])
    def test_a_self_signed_instance_follows_verify_ssl(
        self, tmp_path: Path, *, verify: bool
    ) -> None:
        """A self-signed instance is refused unless ``verify_ssl`` is off."""
        seen: _Seen = []
        with self._peer(seen, tls=self._self_signed(tmp_path)) as base_url:
            result = self._client(base_url, verify_ssl=verify).get("/probe")

        if verify:
            tm.fail(result, has="certificate verify failed")
            tm.that(seen, eq=[])
        else:
            tm.ok(result)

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
