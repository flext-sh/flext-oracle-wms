# AGENTS.md — flext-oracle-wms

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_oracle_wms` · deps: `flext-api`, `flext-cli`, `flext-core`

## Overview

Enterprise Oracle WMS (Warehouse Management System) REST client library. Base for
`flext-tap-oracle-wms`, `flext-target-oracle-wms`, `flext-dbt-oracle-wms`.

## Structure

```text
src/flext_oracle_wms/
├── api.py                    # FlextOracleWmsApi facade: execute / api_endpoints / create_oracle_wms_client
├── exceptions.py             # `e`: FlextOracleWmsErrors
├── _utilities/
│   └── client.py            # the only WMS client (held as _client), over FlextApi
├── constants.py typings.py protocols.py models.py utilities.py   # AUTO-GENERATED facets
└── _models/ _protocols/
```

## Code Map

| Symbol              | Kind  | Location               | Role                                                           |
| ------------------- | ----- | ---------------------- | -------------------------------------------------------------- |
| `FlextOracleWmsApi` | class | `api.py`               | facade: `execute`, `api_endpoints`, `create_oracle_wms_client` |
| WMS client          | class | `_utilities/client.py` | REST client (`_client`)                                        |

## Conventions (specific to this package)

- Client creation resolves base URL, timeout and SSL verification **from settings** —
  never embed transport defaults inline.
- The account is a `p.Api.CallCredentials` port: it goes only to the origin of
  `base_url`, never into the default headers. An incomplete account fails the call.
- `start` opens one connection pool that every call shares; `stop` releases it. A call
  outside the two opens and closes its own connection. Neither is thread-safe: call
  them from one thread, before and after the calls.
- Requests/responses are typed `m.*` models.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- Codemod governance (ast-grep + make mod): ADR-014.

## Anti-Patterns / Gotchas

- Go through `FlextOracleWmsApi`; the client is a private `_client`, not a public
  surface.

## Commands

Run from the workspace root (selector-free; the root dispatcher routes to every
member — `PROJECT=` is not a root Make variable):

```bash
make check
make tests
```
