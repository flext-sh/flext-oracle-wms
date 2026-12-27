# Configuration Guide

<!-- TOC START -->

- [Settings](#settings)
- [Environment Variables](#environment-variables)
- [Settings In Code](#settings-in-code)
- [Account Method](#account-method)

<!-- TOC END -->

`FlextOracleWmsSettings` owns every value below, in its `OracleWms` group.

## Settings

| Field                                                                       | Default                 | Effect                                                       |
| --------------------------------------------------------------------------- | ----------------------- | ------------------------------------------------------------ |
| `base_url`                                                                  | `http://localhost:8080` | Address of the instance, and the only origin that receives the account |
| `username`, `password`                                                      | empty                   | The account; with both empty, no credential is sent          |
| `timeout`                                                                   | `30.0`                  | Seconds allowed for one request                              |
| `verify_ssl`                                                                | `True`                  | Verifies the TLS certificate of the instance                 |
| `auth_method`                                                               | `basic`                 | See [Account Method](#account-method)                        |
| `retry_attempts`, `connection_pool_size`, `cache_duration`, `enable_logging`, `api_version` | declared                | None: the HTTP client does not read them                     |

## Environment Variables

The prefix is `FLEXT_ORACLE_WMS_`, followed by the group and two underscores:

```bash
export FLEXT_ORACLE_WMS_ORACLEWMS__BASE_URL="https://your-instance.example.com"
export FLEXT_ORACLE_WMS_ORACLEWMS__USERNAME="your_username"
export FLEXT_ORACLE_WMS_ORACLEWMS__PASSWORD="your_password"
export FLEXT_ORACLE_WMS_ORACLEWMS__TIMEOUT="60"
```

A name without the group, such as `FLEXT_ORACLE_WMS_BASE_URL`, is ignored.

## Settings In Code

Values go inside the `OracleWms` group. A field given outside it is ignored.

```python
from __future__ import annotations

from flext_oracle_wms import FlextOracleWmsSettings

settings = FlextOracleWmsSettings.model_validate({
    "OracleWms": {
        "base_url": "https://test.example.com",
        "username": "test_user",
        "password": "test_password",
    },
})
print(settings.OracleWms.base_url)  # "https://test.example.com"
print(settings.OracleWms.timeout)  # 30.0
```

## Account Method

The runtime client supports `basic` only. With another method and an account
configured, each call returns a failed result.
