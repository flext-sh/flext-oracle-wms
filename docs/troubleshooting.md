# Troubleshooting Guide

<!-- TOC START -->

- [Run everything through Make](#run-everything-through-make)
- [Connection settings](#connection-settings)
- [Errors](#errors)
- [Logging](#logging)
- [Known limitations](#known-limitations)
- [Reporting issues](#reporting-issues)

<!-- TOC END -->

**Common issues and solutions for flext-oracle-wms**

**Version**: 0.12.0-dev | **Status**: Framework troubleshooting

## Run everything through Make

Diagnose from the workspace root with the declared verbs; direct `pytest`, `ruff`,
`pyrefly` or `uv` runs are not evidence, and locks change only through `make upg`.

```bash
make help
make setup
make check
make tests
```

A broken or missing verb is a defect in its generator owner (flext-infra); repair it
there instead of routing around it.

## Connection settings

Connection values come from the typed settings singleton, overridden through
`FLEXT_ORACLE_WMS_` environment variables with `__` as the nested delimiter (for
example `FLEXT_ORACLE_WMS_ORACLEWMS__BASE_URL`). `api_version` is a string such as
`LGF_V10`, not an enum.

```python
from __future__ import annotations

from flext_oracle_wms import settings

wms = settings.OracleWms
print(wms.base_url, wms.api_version, wms.timeout)
```

The default `base_url` points at a local endpoint, so calls fail until a real
Oracle WMS Cloud URL and credentials are configured. Connectivity tests skip when no
test environment is configured in the untracked `.env`.

## Errors

The package exposes one error family, `FlextOracleWmsErrors` (alias `e`): `e.Error`
is the base Oracle WMS error and `e.ValidationError` is the validation error. There are
no separate connection or entity-not-found exception classes; failures of client calls
arrive as failed results (`r`), not exceptions.

```python
from __future__ import annotations

from flext_oracle_wms import e

assert issubclass(e.ValidationError, e.Error)
```

A Pydantic `ValidationError` from settings means a provided value has the wrong
type or format; fix the environment value, never the model.

## Logging

```python
from __future__ import annotations

from flext_core import u

logger = u.fetch_logger(__name__)
logger.debug("Debug message")
```

## Known limitations

- Only the legacy API endpoints listed by `FlextOracleWmsApi.api_endpoints()` are
  implemented; modern LGF v10 operations such as `pick_confirm` are not.
- Authentication supports the configured `auth_method`; OAuth2 is not implemented.

## Reporting issues

Open an issue in the flext-oracle-wms repository with the exact Make command, its
exit status and the first traceback.
