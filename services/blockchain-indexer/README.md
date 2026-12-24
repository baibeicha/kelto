# blockchain-indexer

Testnet observations and confirmations · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Follow testnet blocks and logs, track confirmation depth and signal reorganizations. Keep chain observations separate from financial postings.

## First acceptance check

Replaying a block preserves event identity and an orphaned block invalidates its observations.

[Kelto service catalog](../../README.md#microservices)
