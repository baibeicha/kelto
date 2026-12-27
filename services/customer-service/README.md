# customer-service

Customer profiles and contact preferences · Java · Spring Boot

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Use the shared person_id (UUIDv7) as customers.id. Own the synthetic customer profile, virtual KYC and onboarding status. A profile can exist before SSO enrollment. Follow the [onboarding stages](../../docs/identity.md#onboarding). Publish changes without exposing credentials.

## First acceptance check

Editing a contact preference leaves the login identity unchanged.

[Kelto service catalog](../../README.md#microservices)
