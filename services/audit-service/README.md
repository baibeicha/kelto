# audit-service

Audit history for business and operator actions · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Record actor, action, resource, time, outcome and correlation ID. Exclude credentials and raw tokens.

## First acceptance check

A transfer can be traced across services by correlation ID without exposing authentication secrets.

[Kelto service catalog](../../README.md#microservices)
