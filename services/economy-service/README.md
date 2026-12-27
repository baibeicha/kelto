# economy-service

Reproducible simulations of households and businesses · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Generate economic actors, advance a simulation clock and submit synthetic operations through public service contracts. Record the scenario version and seed.

Assign a [person_id](../../docs/identity.md#person-identity) when a simulated person first appears. Persist the scenario actor-to-UUID mapping with the replay fixture and reuse it during replay. Organizations have distinct IDs.

## First acceptance check

Replaying the same seed, scenario and inputs generates the same ordered intents.

[Kelto service catalog](../../README.md#microservices)
