# credit-service

Loan agreements and repayment schedules · Java · Spring Boot

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Calculate simulated loan terms, track installments and apply repayments using confirmed ledger entries.

Own the [loan issuance Saga](../../docs/sagas.md#loan-issuance) and resume unfinished operations after restart.

## First acceptance check

An early repayment reduces outstanding principal exactly once and produces an updated schedule.

[Kelto service catalog](../../README.md#microservices)
