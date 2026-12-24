# fraud-service

Transaction risk scoring · Python · FastAPI

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Score an operation from its context and prior behavior. Return the risk estimate, reason codes and model version for simulated review.

## First acceptance check

Replaying a past transaction never uses later transactions as features.

[Kelto service catalog](../../README.md#microservices)
