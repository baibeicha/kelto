# scheduler-service

Scheduled triggers and retries · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Track due times and emit triggers with stable occurrence identifiers. Domain services own business calculations.

## First acceptance check

Restarting after a missed trigger preserves the original occurrence ID.

[Kelto service catalog](../../README.md#microservices)
