# exchange-service

Currency conversion quotes · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Calculate source and destination amounts, rounding, fees and expiry from market data and tariffs. Send accepted exchanges to the ledger as balanced postings per currency.

## First acceptance check

Accepting an expired quote requires a new quote and creates no posting.

[Kelto service catalog](../../README.md#microservices)
