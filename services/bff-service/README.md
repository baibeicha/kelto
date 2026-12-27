# bff-service

Browser backend · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Package the compiled [Web](../../apps/web) and [Operations](../../apps/ops) React builds. Serve each on its own approved origin with a separate confidential OIDC client and server-side session namespace. Select the build and client from trusted deployment configuration. Never route an unknown host to Operations.

Handle login, callback, token refresh and logout. Forward approved REST requests to [API Gateway](../api-gateway) with the server-held access token. Preserve request bodies and idempotency keys. Strip browser credentials and untrusted identity headers before forwarding. See [identity design](../../docs/identity.md).

## First acceptance checks

- A deep link loads the correct portal. Missing assets and unknown API paths do not return the SPA shell.
- Browser JavaScript receives no OAuth tokens. A Web cookie cannot open an Operations session.
- Concurrent requests trigger one refresh per session. A rejected refresh ends the local session.
- Logging out invalidates the server session. A forged cross-origin transfer request makes zero calls to Gateway.

[Kelto service catalog](../../README.md#microservices)
