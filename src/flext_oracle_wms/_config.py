"""FlextOracleWmsConfig — frozen, validated config singleton (ADR-005).

Every ``config/*.yaml`` file is auto-discovered and deep-merged at first
``fetch_global`` call. Each root-level YAML domain is a declared typed field
validated once into the pure-Pydantic ``config_models`` shapes and exposed as
``config.<domain>`` — never a model-less dict subscript.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Annotated, Self

from flext_cli import FlextCliConfig
from pydantic import BaseModel, Field, JsonValue

from flext_oracle_wms import FlextOracleWmsModelsConfig


class FlextOracleWmsConfig(FlextCliConfig):
    """OracleWms config auto-loaded from ``config/*.yaml`` and validated via models.

    The fleet-converged config inherits only the declared frozen config
    capability base (``config_bases`` precedence: meltano -> cli -> core); the
    adjustable runtime settings keep their own independent lifecycle.
    """

    # Instance machinery stays plain object semantics so no upstream singleton
    # ``__new__`` leaks into the config singleton; the inherited pydantic
    # ``__init__`` still runs the frozen, YAML-validated construction and the
    # inherited pydantic ``__setattr__`` keeps the frozen guard.
    def __new__(
        cls, *args: JsonValue | BaseModel, **kwargs: JsonValue | BaseModel
    ) -> Self:
        _ = args, kwargs
        return object.__new__(cls)

    # LSP requires ``__eq__``'s parameter to accept every object; the
    # ``ban-broad-annotation`` dunder carve-out does not reach typed parameters,
    # so this is the scoped admission of that tooling conflict (the only correct
    # annotation for an equality operand).
    def __eq__(self, other: object) -> bool:
        """Identity equality per the frozen-config singleton contract.

        Returns:
            The resulting ``bool``.

        """
        return object.__eq__(self, other)

    def __hash__(self) -> int:
        """Identity hash per the frozen-config singleton contract.

        Returns:
            The resulting ``int``.

        """
        return object.__hash__(self)

    # NOTE (multi-agent): config-scaffold — the packaged ``config/`` dir name
    # is owned by ``flext_core`` (``CONFIG_DIR_NAME``); ``FlextConfig`` anchors
    # the YAML SSOT to the packaged ``config/`` regardless of the caller's CWD.

    http: Annotated[
        FlextOracleWmsModelsConfig.Http,
        Field(description="HTTP response-classification thresholds."),
    ]
    api: Annotated[
        FlextOracleWmsModelsConfig.Api,
        Field(description="Runtime API connection defaults."),
    ]
    processing: Annotated[
        FlextOracleWmsModelsConfig.Processing,
        Field(description="Batch, page and schema processing limits."),
    ]
    filtering: Annotated[
        FlextOracleWmsModelsConfig.Filtering,
        Field(description="Query-filter construction limits."),
    ]
    entities: Annotated[
        FlextOracleWmsModelsConfig.Entities,
        Field(description="Entity-name validation rules."),
    ]
    auth: Annotated[
        FlextOracleWmsModelsConfig.Auth,
        Field(description="OAuth2 authentication policy."),
    ]
    environments: Annotated[
        FlextOracleWmsModelsConfig.Environments,
        Field(description="Named Oracle WMS environment base URLs."),
    ]
    api_endpoints: Annotated[
        Mapping[str, FlextOracleWmsModelsConfig.ApiEndpoint],
        Field(description="Oracle WMS API endpoint catalog by name."),
    ]


config: FlextOracleWmsConfig
"""The process-wide frozen config singleton; resolved on first read."""


def __getattr__(name: str) -> FlextOracleWmsConfig:
    """Resolve the config singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "config":
        return FlextOracleWmsConfig.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextOracleWmsConfig", "config"]
