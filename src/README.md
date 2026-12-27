# FLEXT Oracle WMS - Source Code

The source of the client library of the Oracle WMS Cloud REST service.

- [Architecture](../docs/architecture.md) - modules, HTTP client and account
- [Configuration](../docs/configuration.md) - settings and environment variables
- [Development](../docs/development.md) - commands and standards
- [Examples](../examples/README.md) - runnable examples
- [Project README](../README.md) - overview and generated reference

## Use

```python
from __future__ import annotations

from flext_oracle_wms import FlextOracleWmsApi, m

result = FlextOracleWmsApi.create_oracle_wms_client(
    m.OracleWms.AuthSettings(
        method="basic", username="your_username", password="your_password"
    )
)
print(result.success)
```

The address comes from `FLEXT_ORACLE_WMS_ORACLEWMS__BASE_URL`. A failed operation is a
failed result with its reason in `error`, not an exception.

## Oracle Reference

- [Oracle WMS Cloud documentation](https://docs.oracle.com/en/cloud/saas/warehouse-management/)
- [REST API reference](https://docs.oracle.com/en/cloud/saas/warehouse-management/25b/owmre/)
