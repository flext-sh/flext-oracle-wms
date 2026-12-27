# flext-oracle-wms Architecture

<!-- TOC START -->

- [Module Structure](#module-structure)
- [HTTP Client](#http-client)
- [Account](#account)
- [What Is Not Proven](#what-is-not-proven)
- [Related Documentation](#related-documentation)

<!-- TOC END -->

This package is the client library of the Oracle WMS Cloud REST service. It owns the
endpoints and models of that product. The transport belongs to `flext-api`, as
[ADR-040](https://github.com/flext-sh/flext/blob/0.12.0-dev/docs/architecture/adr/040-outbound-http-capability-ownership.md)
decides.

## Module Structure

```text
src/flext_oracle_wms/
├── api.py                 # FlextOracleWmsApi facade
├── cli.py                 # Command line
├── _settings.py           # FlextOracleWmsSettings: environment values
├── _config.py             # FlextOracleWmsConfig: business rules
├── constants.py typings.py protocols.py models.py utilities.py   # facades
├── exceptions.py          # FlextOracleWmsErrors
├── _constants/ _typings/ _protocols/ _models/                    # facade parts
└── _utilities/
    ├── auth.py            # Rules of the account and its Basic credential
    ├── client.py          # u.OracleWms.Client, the only HTTP client
    ├── discovery.py       # Entity discovery
    └── filtering.py       # Record filters
```

## HTTP Client

`u.OracleWms.Client` calls the service through one `FlextApi`. No module under `src/`
imports an HTTP library.

- `base_url`, `timeout` and `verify_ssl` of the settings reach the transport.
- Between `start` and `stop`, every call shares one connection pool. Without `start`, a
  call opens and closes its own connection.
- A transport failure and a status of 400 or more are failed results, never exceptions.
- There is no retry and no cache.

## Account

`u.OracleWms.Client` presents the account as a Basic credential that implements
`p.Api.CallCredentials`. `flext-api` sends it only to the origin of `base_url`. It is one
header of one product, so it stays here; `flext-auth` owns token flows.

The runtime client supports Basic only. `oauth2` and `api_key` exist as names of a
method, and a client with one of them returns a failed result.

## What Is Not Proven

The tests use local servers and test addresses. No real Oracle WMS Cloud instance was
called.

## Related Documentation

**Within Project**:

- [Getting Started](getting-started.md) - Installation and basic usage
- [Configuration](configuration.md) - Settings and environment variables
- [API Reference](api-reference/README.md) - Generated API documentation
- [Integration Guide](guides/integration.md) - Integration patterns
- [Development](development.md) - Development guidelines

**Across Projects**:

- [flext-core Foundation](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/architecture/overview.md) -
  Clean architecture and CQRS patterns
- [flext-core Service Patterns](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/guides/service-patterns.md) -
  Service patterns and dependency injection
- [flext-db-oracle Integration](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-db-oracle/AGENTS.md) -
  Oracle database integration
