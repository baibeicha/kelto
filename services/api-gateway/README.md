# api-gateway

Request routing and edge policies · Go · Flecta

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Route requests to service APIs, propagate correlation IDs and apply request limits. Downstream APIs enforce their own authorization rules.

The [BFF](../bff-service) owns browser cookies, OAuth callbacks and React assets. Accept its API requests with access tokens. Use a REST reverse proxy with an explicit method and path allowlist. Stream ordinary request and response bodies unchanged, reuse upstream connections and bound request sizes and deadlines. Preserve query parameters, status codes, trace context and idempotency keys. Strip untrusted identity headers. Never expose private gRPC endpoints or automatically replay a transfer POST.

## First acceptance checks

A client-supplied identity header cannot override the verified subject. A test upstream receives the original JSON bytes and idempotency key. A dropped response after a POST results in one upstream attempt. Benchmark throughput and p95/p99 latency against direct requests using identical payloads and concurrency.

[Kelto service catalog](../../README.md#microservices)
