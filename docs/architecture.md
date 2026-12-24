# Kelto architecture

## Deployment choices

The [catalog](../README.md#microservices) lists 27 planned service processes and one offline ML worker. Consul runs as infrastructure. It provides discovery and non-secret settings without a separate Eureka server or Spring Cloud Config deployment.

| Environment | Find a service | Select a replica | Configuration |
| --- | --- | --- | --- |
| Isolated development | Explicit addresses or Compose DNS | Single endpoint | Validated file |
| Compose with Consul | Consul Health API or explicitly configured Consul DNS | Client picker from passing instances | Consul KV |
| Multiple Docker hosts | Agent per host with routable addresses on a private network | Client picker | Secured Consul cluster |
| Kubernetes target | CoreDNS and ClusterIP Services | Cluster network per connection | ConfigMap files or Consul KV, one source per deployment |

The [sandbox](../infra) implements only the local Consul agent and probe. Multiple independent Docker bridges do not route to each other. Register a reachable host and published port or a routable overlay address. Give replicas unique IDs, register readiness checks and deregister on shutdown. Bound the age of cached addresses. If no valid endpoint remains, return an unavailable result. Long-lived HTTP/2 connections can concentrate traffic on one replica. Measure before adding request-level balancing.

## Network boundaries

- Inbound clients use the API gateway. SSO handles login. Each downstream API checks authorization.
- Internal calls use service names and private networking. Consul supplies addresses and configuration, while business requests go directly to the chosen instance.
- External provider requests use [egress-service](../services/egress-service). Market data, blockchain and notification clients request named operations. Internal applications must have no direct internet route. Attach only egress to a dedicated outbound network and enforce policy outside application code.
- In Kubernetes require an enforcing network plugin, default-deny policies and explicit allowances for DNS, required peers and outbound providers. In multi-host deployments protect discovery and configuration with private networking, ACLs and TLS.

## Proposed transfer flow

This is a discussion draft. Start with HTTP and JSON for commands and queries. Use asynchronous facts for independent consumers. Broker, cache and persistence technologies remain undecided.

```mermaid
sequenceDiagram
    participant G as API Gateway
    participant T as Transfer
    participant L as Ledger
    participant C as Consumers
    G->>T: Create transfer with idempotency key
    T->>T: Persist intent and validate prerequisites
    T->>L: Post balanced batch with operation ID
    alt Confirmed
        L-->>T: Posting ID and status
    else Timeout
        T->>L: Query by same operation ID
        L-->>T: Known status or unresolved
    end
    T-->>G: Confirmed, rejected or pending
    opt Confirmed state transition
        T-->>C: transfer.completed.v1 via outbox
    end
```

1. Bind the idempotency key to caller and request content. Reuse returns the existing result. A conflicting payload is rejected.
2. Transfer obtains account eligibility, a versioned fee quote and a fraud assessment. On missing mandatory checks, hold the request for review or retry. Never interpret a timeout as approval.
3. Ledger owns spendable balances. Atomically enforce funds, currency balance and unique operation ID. A lost reply leaves Transfer pending until reconciliation. Repeat only with the same operation ID and payload.
4. Save the confirmed transfer state and its outbox record together. A publisher retries delivery. Notification, analytics and realtime consumers deduplicate by event ID. A failed notification cannot reverse a posting.
5. Propagate trace IDs across requests and events. Keep tokens and customer profiles out of event payloads. Version contracts under [contracts](../contracts) when the interfaces are agreed.
