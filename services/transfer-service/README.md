# transfer-service

Internal transfers and operation status · Java · Spring Boot

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Validate the request, collect eligibility, fee and risk results, then submit a single posting batch to the ledger. Reconcile ambiguous outcomes by operation ID.

Own the [transfer workflow](../../docs/sagas.md#transfer) and resume unfinished operations after restart.

## First acceptance check

Retrying after a lost response returns the existing transfer without a second debit.

[Kelto service catalog](../../README.md#microservices)
