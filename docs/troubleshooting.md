# Troubleshooting Guide

<!-- TOC START -->

- [Common Issues](#common-issues)
  - [Connection Issues](#connection-issues)
  - [Type Safety Issues](#type-safety-issues)
  - [FLEXT Compliance Issues](#flext-compliance-issues)
  - [Testing Issues](#testing-issues)
  - [Development Environment Issues](#development-environment-issues)
  - [Oracle WMS Specific Issues](#oracle-wms-specific-issues)
  - [Performance Issues](#performance-issues)
- [Error Messages Reference](#error-messages-reference)
  - [Common Error Patterns](#common-error-patterns)
- [Debugging Tips](#debugging-tips)
  - [Enable Debug Logging](#enable-debug-logging)
  - [Type Checking](#type-checking)
  - [Test Debugging](#test-debugging)
- [Getting Help](#getting-help)
  - [Documentation Resources](#documentation-resources)
  - [Known Limitations](#known-limitations)
  - [Reporting Issues](#reporting-issues)

<!-- TOC END -->

**Common issues and solutions for flext-oracle-wms**

**Version**: 0.12.0-dev | **Last Updated**: April 14, 2026 | **Status**: Framework
troubleshooting · 1.0.0 Current

---

## Common Issues

### Connection Issues

#### "Connection failed with test settings"

**Symptom**: Connection tests fail with network errors

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_oracle_wms import FlextOracleWmsClient, FlextOracleWmsModuleSettings

# Expected behavior with current implementation
settings = FlextOracleWmsModuleSettings.for_testing()
client = FlextOracleWmsClient(settings)
result = client.test_connection()  # Expected to fail
```

**Cause**: Tests use fake URL `"https://test.example.com"`

**Solution**: This is expected behavior. For real Oracle WMS connectivity:

1. Obtain actual Oracle WMS Cloud instance URL
1. Configure proper authentication credentials
1. Implement real Oracle WMS integration (currently not available)

#### "Import errors from flext_core"

**Symptom**: Cannot import flext_core components

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)
```

**Cause**: `get_logger` doesn't exist in flext_core

**Solution**: Use correct flext_core imports:

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_core import u

logger = u.fetch_logger(__name__)
```

### Type Safety Issues

#### MyPy errors with dynamic attributes

**Symptom**: MyPy reports missing attributes on exception classes

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_oracle_wms import FlextOracleWmsError

error = FlextOracleWmsError("message", field="username")
# tm.that(error.field, eq="username")  # MyPy error: attribute not found
```

**Solution**: Exception classes now declare attributes explicitly:

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_oracle_wms import FlextOracleWmsError

# Exception classes have been updated with proper type annotations
error = FlextOracleWmsError("message", field="username")
# tm.that(error.field, eq="username")  # Now works with MyPy
```

#### Configuration type mismatches

**Symptom**: Type errors with configuration objects

**Solution**: Use proper configuration types:

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_oracle_wms import FlextOracleWmsApiVersion, FlextOracleWmsModuleSettings

settings = FlextOracleWmsModuleSettings(
    api_version=FlextOracleWmsApiVersion.V1,  # Use enum, not string
    oracle_wms_timeout=30,  # Use int, not float
)
```

### FLEXT Compliance Issues

#### httpx usage violations

**Symptom**: Code uses httpx directly instead of flext-api

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)
```

**Solution**: This requires implementation work:

1. Replace httpx imports with flext-api
1. Migrate HTTP client patterns
1. Update authentication mechanisms

**Current Status**: Known violation requiring architectural changes

#### Multiple classes per module

**Symptom**: Modules contain multiple classes (71 total)

**Solution**: This requires architectural refactoring:

1. Consolidate to single unified class per module
1. Convert standalone classes to nested helpers
1. Follow FLEXT domain service patterns

**Current Status**: Known violation requiring significant refactoring

### Testing Issues

#### Tests expecting failures

**Symptom**: Tests are designed to expect network failures

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_core import u
from flext_oracle_wms import FlextOracleWmsClient, FlextOracleWmsModuleSettings

logger = u.fetch_logger(__name__)


def test_real_connection() -> None:
    # This test expects to fail with test settings
    settings = FlextOracleWmsModuleSettings.for_testing()
    client = FlextOracleWmsClient(settings)
    try:
        client.test_connection()  # Expected with fake URLs
    except ConnectionError:
        logger.debug("connection failed as expected with fake URLs")
```

**Solution**: This is expected behavior with current test configuration

#### Invalid type arguments in tests

**Symptom**: Tests intentionally pass wrong types to test validation

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_oracle_wms import FlextOracleWmsUtilitiesFiltering

filter_engine = FlextOracleWmsUtilitiesFiltering.Filter()
filter_engine.filter_records("not_a_list", {})  # Intentionally wrong type
```

**Solution**: These are negative tests. Use `# type: ignore` if needed for intentional
type violations in tests

### Development Environment Issues

#### Poetry installation problems

**Symptom**: Poetry install fails or dependencies conflict

**Solution**:

```bash
# Clean installation
rm -rf .venv uv.lock
make setup
```

#### PYTHONPATH issues

**Symptom**: Cannot import project modules

**Solution**: Set correct PYTHONPATH:

```bash
export PYTHONPATH=src
# Or use make commands which set this automatically
make test
```

### Oracle WMS Specific Issues

#### Missing modern API endpoints

**Symptom**: Cannot access LGF v10 APIs

**Current Status**: Known limitation

- Only 22 legacy API endpoints implemented
- Missing modern LGF v10 APIs like `pick_confirm`, `bulk_update_inventory_attributes`
- Requires implementation work

#### Authentication limitations

**Symptom**: Cannot authenticate with real Oracle WMS Cloud

**Current Status**: Known limitation

- Only test authentication implemented
- No OAuth2 implementation
- No real Oracle WMS Cloud connectivity

### Performance Issues

#### Slow test execution

**Solution**: Use faster test commands:

```bash
pytest -x --tb=short # Stop on first failure, short traceback
pytest --maxfail=1   # Stop after one failure
```

#### Memory usage during development

**Solution**: Use efficient development practices:

```bash
# Use make commands which are optimized
make test
make check
```

## Error Messages Reference

### Common Error Patterns

#### "ValidationError in configuration"

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

# Pydantic validation error:
# ValidationError: field required (type=value_error.missing)
```

**Solution**: Ensure all required configuration fields are provided

#### "FlextOracleWmsConnectionError with retry_count"

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_oracle_wms import FlextOracleWmsConnectionError

error = FlextOracleWmsConnectionError("failed", retry_count=3)
tm.that(error.retry_count, eq=3)  # Now works after exception class updates
```

#### "Entity not found" errors

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_oracle_wms import FlextOracleWmsEntityNotFoundError

error = FlextOracleWmsEntityNotFoundError("Entity missing", entity_name="test")
tm.that(error.entity_name, eq="test")  # Properly handled
```

## Debugging Tips

### Enable Debug Logging

```python
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

import logging

from flext_core import u

logging.basicConfig(level=logging.DEBUG)

logger = u.fetch_logger(__name__)
logger.debug("Debug message")
```

### Type Checking

```bash
# Comprehensive type checking
mypy src/
pyright

# Check specific file
mypy src/flext_oracle_wms/wms_client.py
```

### Test Debugging

```bash
# Run specific test with verbose output
pytest tests/test_client.py::test_specific_function -v

# Debug test with pdb
pytest --pdb tests/test_client.py
```

## Getting Help

### Documentation Resources

- **[Getting Started](getting-started.md)** - Installation and setup
- **[API Reference](api-reference/README.md)** - Generated API documentation
- **[Configuration](configuration.md)** - Settings and environment
- **[Development](development.md)** - Development guidelines

### Known Limitations

This is a framework requiring implementation:

1. **No real Oracle WMS connectivity** - Tests use fake URLs
1. **Missing modern APIs** - LGF v10 endpoints not implemented
1. **FLEXT compliance gaps** - httpx usage, class architecture violations
1. **Limited authentication** - No OAuth2 implementation

### Reporting Issues

When reporting issues, include:

1. **Error message** - Full error text
1. **Environment** - Python version, OS
1. **Configuration** - Sanitized configuration (no passwords)
1. **Steps to reproduce** - Minimal example
1. **Expected vs actual behavior**

---

**Last Updated**: April 14, 2026 | **Status**: Framework troubleshooting guide · 1.0.0
Current
