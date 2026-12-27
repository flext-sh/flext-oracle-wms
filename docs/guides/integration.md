# Integration Documentation

<!-- TOC START -->

- [Integration Status](#integration-status)
- [Open Work](#open-work)

<!-- TOC END -->

## Integration Status

- **flext-core** - fallible operations return `r`
- **flext-api** - the one HTTP client of this package calls the service with `FlextApi`
- **Account** - a Basic credential that implements `p.Api.CallCredentials`; it stays in
  this package, because `flext-auth` owns token flows and this service uses none here

[FLEXT Ecosystem Integration](flext-ecosystem.md) has the other libraries.

## Open Work

- Call a real Oracle WMS Cloud instance; the tests use local servers and test addresses
- Check the endpoint catalog against the published LGF v10 REST reference
