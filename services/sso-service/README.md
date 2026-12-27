# sso-service

Single sign-on and identity lifecycle · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Use the reusable OAuth authorization server and OpenID Connect provider extension developed in Flecta. Kelto owns identity binding, enrollment, sessions, MFA and role assignments. Use the same UUIDv7 for the person, identities.id and first-party user subject. Register the customer and operations portals as separate clients. Own sign-in, session lifecycle and logout.

Support both TOTP and WebAuthn passkeys with user verification, including phone fingerprint unlock where supported. See [identity boundaries and recovery](../../docs/identity.md).

## First acceptance check

Signing in once permits access to authorized clients. A customer session alone grants no operator privileges.

[Kelto service catalog](../../README.md#microservices)
