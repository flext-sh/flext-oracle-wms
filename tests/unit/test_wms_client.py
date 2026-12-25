"""Public Oracle WMS client projection contracts.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from tests import FlextOracleWmsApi, config, m, tm


class TestsFlextOracleWmsWmsClient:
    """Observable client behavior exposed by the public API facade."""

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
