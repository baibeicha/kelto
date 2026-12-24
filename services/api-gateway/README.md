# api-gateway

Request routing and edge policies · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Route requests to service APIs, propagate correlation IDs and apply request limits. Downstream APIs enforce their own authorization rules.

## First acceptance check

A client-supplied identity header cannot override the verified subject.

[Kelto service catalog](../../README.md#microservices)
