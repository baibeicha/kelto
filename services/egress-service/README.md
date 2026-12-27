# egress-service

Outbound provider access · Go · Flecta · TrectaCore

**Status** · Planned microservice. This directory contains the design brief only.

## Scope

Expose named operations for external providers, starting with market quotes and testnet RPC. Flecta handles application wiring and the internal API. Use TrectaCore for outbound transport. Keep the service independent of the full Trecta Egress deployment.

- Authenticate the calling workload and check permissions for the requested operation.
- Map a provider ID to a trusted destination, method and path. Reject arbitrary URLs and redirects. Enforce destination policy on connection, including resolved addresses.
- Inject provider credentials from a secret source only after authorization. Never forward caller cookies or bearer tokens to the provider.
- Bound request size, response size, concurrency and duration. Retry only when the operation is safe to repeat.
- Record trace ID, provider, latency and outcome. Omit credentials and sensitive payloads.

## Provider credentials

Bind each operation to a trusted destination and an optional credential reference in service-controlled policy. The RPC caller supplies neither a secret path nor a destination URL. Check caller authorization before resolving anything. Only attach the approved provider header to the outbound request. Return typed results and sanitized errors.

Use one SecretProvider interface with Flecta config/vault for HashiCorp Vault KV and an explicitly selected mounted-file adapter for local development. Keep the configured mount explicit and reject mismatched references. Reject missing or empty required credentials before any upstream call. Bound any cache lifetime and test rotation. Never expose a general secret retrieval RPC.

## First acceptance check

Use a mock upstream. An authorized market quote reaches only its mapped destination. A disallowed destination or caller produces zero upstream requests. Verify that timeouts terminate the call and logs contain no credentials. Check that unauthorized callers trigger zero secret lookups and that reflected credentials stay out of responses, logs and spans.

Restrict direct internet access at the network layer. See [network boundaries](../../docs/architecture.md#network-boundaries).

[Kelto service catalog](../../README.md#microservices)
