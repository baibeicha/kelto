# ledger-service

Double-entry postings and authoritative balances · Java · Spring Boot

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Accept balanced posting batches keyed by operation ID. Commit all entries atomically and reject conflicting retries.

## First acceptance check

Two concurrent submissions of one batch produce one posting. An unbalanced batch changes no balance.

[Kelto service catalog](../../README.md#microservices)
