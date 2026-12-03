# Development Guide

<!-- TOC START -->

- [Development Setup](#development-setup)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
- [Development Commands](#development-commands)
  - [Quality Gates](#quality-gates)
  - [Testing](#testing)
  - [Type Safety](#type-safety)
- [Code Standards](#code-standards)
  - [FLEXT Compliance Requirements](#flext-compliance-requirements)
  - [Error Handling Standards](#error-handling-standards)
  - [Type Safety Requirements](#type-safety-requirements)
- [Testing Strategy](#testing-strategy)
  - [Current Test Structure](#current-test-structure)
  - [Test Requirements](#test-requirements)
  - [Current Test Limitations](#current-test-limitations)
- [Implementation Priorities](#implementation-priorities)
  - [Phase 1: FLEXT Compliance (Weeks 1-2)](#phase-1-flext-compliance-weeks-1-2)
  - [Phase 2: Oracle WMS Integration (Weeks 3-4)](#phase-2-oracle-wms-integration-weeks-3-4)
  - [Phase 3: Enhanced Features (Weeks 5-6)](#phase-3-enhanced-features-weeks-5-6)
- [Code Review Guidelines](#code-review-guidelines)
  - [Pre-commit Requirements](#pre-commit-requirements)
  - [Review Checklist](#review-checklist)
- [Development Environment](#development-environment)
  - [IDE Configuration](#ide-configuration)
  - [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)
  - [Common Issues](#common-issues)
  - [Development Tools](#development-tools)

<!-- TOC END -->

**Development workflow and guidelines for flext-oracle-wms**

**Version**: 0.12.0-dev | **Last Updated**: April 14, 2026 | **Status**: Framework
requiring implementation · 1.0.0 Current

---

## Development Setup

### Prerequisites

- **Python 3.13+** - Required for modern patterns and type safety
- **Poetry** - Dependency management
- **Oracle WMS Cloud access** - For real integration testing (not currently available)

### Installation

```bash
# Clone and setup
git clone <flext-oracle-wms-repo>
cd flext-oracle-wms
make setup

# Verify installation
make check  # Run all quality gates
```

## Development Commands

### Quality Gates

```bash
make lints # Fast lint and type feedback between edits
make check # The single gate: converges generation, fixes and formatting, then verifies
make tests # Incremental Testmon test run
```

Ruff is the only linter and formatter and Pyrefly the only type checker; both run
inside `make lints` and `make check`. Direct `pytest`, `ruff`, `pyrefly`, `mypy` or
`pyright` runs are not evidence.

## Code Standards

### FLEXT Compliance Requirements

Current compliance gaps requiring implementation:

#### 1. HTTP Client Compliance (Critical)

HTTP access goes through `FlextOracleWmsApi.create_flext_http_client`; no module
under `src/` imports httpx directly.

#### 2. Class Architecture Compliance (Critical)

```python
from __future__ import annotations

from flext_core import s


# Current: Multiple classes per module (71 classes total)
class WmsClient:
    pass


class WmsHelper:
    pass  # ❌ VIOLATION


# Required: Single unified class per module
class FlextOracleWmsClient(s):
    class _ClientHelper:  # ✅ NESTED HELPER
        pass
```

#### 3. Authentication Integration (High Priority)

```python
from __future__ import annotations

from flext_auth import FlextAuth  # ✅ REQUIRED


# Current: Custom authentication
class CustomAuth:
    pass  # ❌ VIOLATION


# Required: flext-auth integration

_ = FlextAuth  # reference without instantiating the auth facade
```

### Error Handling Standards

All operations must use r pattern:

```python
from __future__ import annotations

from flext_core import p, r


def operation() -> p.Result[str]:
    try:
        # Operation logic
        result = "ok"
        return r.ok(result)
    except ValueError as e:
        return r.fail(f"Operation failed: {e}")
```

### Type Safety Requirements

- **100% MyPy compliance** - Zero type errors tolerated
- **Pydantic models** - All data structures validated
- **No `object` types** - Explicit typing required
- **No `type: ignore`** - Fix types at source

## Testing Strategy

### Current Test Structure

```text

tests/
├── test_client.py         # Client functionality tests
├── test_config.py         # Configuration tests
├── test_discovery.py      # Entity discovery tests
├── test_exceptions.py     # Exception handling tests
├── test_filtering.py      # Data filtering tests
└── ...                    # Additional test modules
```

### Test Requirements

- **90%+ coverage** - Minimum coverage target
- **Real integration preferred** - Minimize mocking
- **r validation** - Test error handling
- **Type safety testing** - Validate type annotations

### Current Test Limitations

Tests currently use fake URLs and expect failures:

```python
from __future__ import annotations

from flext_oracle_wms import FlextOracleWmsModuleSettings


def test_real_connection() -> None:
    _ = FlextOracleWmsModuleSettings.for_testing()  # Uses test.example.com
    # Connection tests expect network failures with test settings
```

## Implementation Priorities

### Phase 1: FLEXT Compliance (Weeks 1-2)

1. **Consolidate class architecture**

    - Reduce from 71 classes to unified classes per module
    - Implement nested helper pattern

1. **Integrate flext-auth**

    - Replace custom authentication classes
    - Add OAuth2 support for Oracle WMS Cloud

### Phase 2: Oracle WMS Integration (Weeks 3-4)

1. **Add missing LGF v10 APIs**

    - Implement modern pick_confirm API
    - Add bulk_update_inventory_attributes endpoint
    - Add t.JsonValue store data extraction capabilities

1. **Establish real connectivity**

    - Replace fake test URLs with actual Oracle WMS Cloud testing
    - Implement proper authentication testing
    - Validate against real Oracle WMS instances

### Phase 3: Enhanced Features (Weeks 5-6)

1. **Complete Singer protocol implementation**

    - Enhanced tap/target functionality
    - Real-time streaming capabilities

1. **Performance optimization**

    - Connection pooling
    - Intelligent caching strategies

## Code Review Guidelines

### Pre-commit Requirements

```bash
# Required before committing
make check # All quality gates must pass
make tests # All tests must pass
```

### Review Checklist

- [ ] **FLEXT compliance** - No httpx usage, unified classes
- [ ] **Type safety** - Zero MyPy errors
- [ ] **Error handling** - r patterns used
- [ ] **Test coverage** - New code has tests
- [ ] **Documentation** - API changes documented

## Development Environment

### IDE Configuration

Recommended VS Code settings:

```json
{
  "python.defaultInterpreterPath": ".venv/bin/python"
}
```

### Environment Variables

```bash
# Development environment
export FLEXT_DEBUG_MODE=c.ParserBooleanToken.TRUE
export FLEXT_LOG_LEVEL="debug"
```

## Troubleshooting

### Common Issues

1. **Import errors** - Run `make setup` from the workspace root to install the locked environment
1. **Type errors** - Run `make check`; it reports Pyrefly findings with file and line
1. **Test failures** - Check if using correct test configuration
1. **FLEXT compliance** - Review class architecture and HTTP client usage

### Development Tools

```bash
# Debug tools
python -m pdb script.py # Python debugger
python -v script.py     # Verbose imports
```

---

**Last Updated**: April 14, 2026 | **Status**: Framework requiring FLEXT compliance and
Oracle WMS implementation · 1.0.0 Current
