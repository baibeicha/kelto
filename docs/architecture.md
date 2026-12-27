# Kelto architecture

## Deployment choices

The [catalog](../README.md#microservices) lists 28 planned service processes and one offline ML worker. Consul runs as infrastructure. It provides discovery and non-secret settings without a separate Eureka server or Spring Cloud Config deployment.

| Environment | Find a service | Select a replica | Configuration |
| --- | --- | --- | --- |
| Isolated development | Explicit addresses or Compose DNS | Single endpoint | Validated file |
| Compose with Consul | Consul Health API or explicitly configured Consul DNS | Client picker from passing instances | Consul KV |
| Multiple Docker hosts | Agent per host with routable addresses on a private network | Client picker | Secured Consul cluster |
| Kubernetes target | CoreDNS and ClusterIP Services | Cluster network per connection | ConfigMap files or Consul KV, one source per deployment |

The [sandbox](../infra) implements only the local Consul agent and probe. Multiple independent Docker bridges do not route to each other. Register a reachable host and published port or a routable overlay address. Give replicas unique IDs, register readiness checks and deregister on shutdown. Bound the age of cached addresses. If no valid endpoint remains, return an unavailable result. Long-lived HTTP/2 connections can concentrate traffic on one replica. Measure before adding request-level balancing.

## Network boundaries

- Browsers load compiled React assets from the Go BFF and follow redirects to SSO for login. The BFF sends banking requests through the API gateway. Each receiving API evaluates RBAC and ABAC locally. See [identity and access](identity.md).
- Internal calls use service names and private networking. Consul supplies addresses and configuration, while business requests go directly to the chosen instance.
- External provider requests use [egress-service](../services/egress-service). Market data, blockchain and notification clients request named operations. Internal applications must have no direct internet route. Attach only egress to a dedicated outbound network and enforce policy outside application code.
- In Kubernetes require an enforcing network plugin, default-deny policies and explicit allowances for DNS, required peers and outbound providers. In multi-host deployments protect discovery and configuration with private networking, ACLs and TLS.

## Communication decisions

| Boundary | Transport | Responsibility |
| --- | --- | --- |
| Web or Ops → BFF → Gateway → public service handler | REST with JSON | Gateway forwards allowed routes. The destination owns the HTTP contract. |
| Service → service, including online ML inference | gRPC with Protobuf | Call private RPCs directly with deadlines and cancellation. |
| Producer → independent subscribers | Apache Kafka in KRaft mode | Publish committed domain events. Consumers tolerate redelivery. |

Only expose REST endpoints needed by clients. Keep RPC ports private. Flecta, Spring Boot 4.x and FastAPI handle HTTP where needed. Use a gRPC server for internal RPCs. Keep both adapters thin and share application logic within the service. Separate [contract families](../contracts) allow independent evolution.

KRaft manages Kafka cluster metadata. Events use dedicated Protobuf messages. See the [transfer event contract](../contracts#kafka-wire-format). Kafka deployment is planned. The current sandbox only runs Consul and its probe.

## Build and operations

These are design decisions for the first application implementations.

- Java services use Gradle Kotlin DSL and Flyway. Each service owns its versioned SQL migrations and history inside its database.
- Go services use individual modules and a root go.work for local development. Use Flecta db/migrate for forward-only migrations named 0001_init.sql, 0002_add_index.sql and so on. Append a corrective migration instead of editing applied files.
- GitHub Actions runs tests and builds for affected services. Include dependents when shared contracts change. Exercise migrations on an empty database and an upgrade fixture. Check independent Go builds with GOWORK=off. Deployment targets are open.
- Instrument logs, metrics and distributed traces with OpenTelemetry. Export via OTLP to a configurable collector endpoint. Carry trace context through HTTP, gRPC and Kafka headers. Propagate context across the outbox boundary without storing authorization headers or arbitrary baggage. Use trace and span IDs in logs. Keep per-request IDs out of metric labels.
- Limit telemetry to approved attributes. Exclude credentials, sensitive bodies and raw query strings. Test redaction with a synthetic credential and a mock provider that reflects it. Telemetry outages must not prevent a ledger commit. Financial audit records belong in durable application storage.

### Infrastructure decisions

- Use HashiCorp Vault for secrets. For local development, explicitly select a file provider reading service-specific read-only mounts. Never fall back to local files on a Vault failure. Keep secrets out of Consul KV and source control. Scope credentials to their owning service. Only [egress](../services/egress-service) needs credentials for its upstream providers. SSO retains its own signing authority.
- Use SeaweedFS through its S3 API for documents, model artifacts and datasets. Start it when the first service needs object storage. Keep metadata and checksums with the owning service.
- For local observability, run Grafana OTel LGTM in one optional container (grafana/otel-lgtm). OpenTelemetry instrumentation should work without requiring that profile.

## Storage

These are design decisions for local development. The current Compose sandbox still only runs Consul and its probe.

### PostgreSQL

Run one PostgreSQL container. Create a separate database and runtime role for each service that owns relational state, starting with kelto_sso, then kelto_account, kelto_ledger and kelto_transfer as those services come online. Give each service its own migrations. Revoke CONNECT from PUBLIC on each application database and grant access explicitly to its runtime and migration roles. Verify that Transfer cannot connect to Ledger's database. Use gRPC or published events for cross-service data.

Budget connections across all running replicas. Start with small pools and low idle counts. Include migrations and administrative headroom when comparing total pool limits with max_connections. A single instance shares resource limits and a failure domain.

### Java persistence

Use JPA for entity lifecycles such as customer profiles and agreements. Prefer Spring JDBC for posting batches, conditional balance changes and outbox worker queries. Choose per operation. When mixing JPA and JdbcTemplate within a local transaction, use the same DataSource and a compatible JpaTransactionManager and JPA dialect. Flush pending JPA writes before dependent SQL. Refresh affected managed entities after direct updates. Test rollback of both writes together.

### Redis

Run one standalone Redis container. Proposed logical database assignments:

| Index | Owner | Example key pattern |
| --- | --- | --- |
| 0 | sso-service | `sso:session:*` |
| 1 | api-gateway | `gateway:rate:*` |
| 2 | market-data-service | `market:quote:*` |
| 3 | bff-service | `bff:web:*` and `bff:ops:*` |

Configure the index per connection pool, including reconnects. Keep service prefixes and restrict ACLs by key pattern and required commands. Do not grant application clients flush commands. Logical databases share memory, eviction policy and persistence. Redis Cluster supports only DB 0, so retain distinct prefixes even with separate indexes.

Set TTLs and bound cache growth. If sharing sessions with disposable caches, start with noeviction and monitor rejected writes. Treat a failed session write as a failed login. Keep balances, posting uniqueness, Saga state and outbox records in PostgreSQL. Verify that clearing the quote cache cannot affect a committed transfer.

### Deferred analytics

Add ClickHouse when analytics or model training needs historical queries. Keep it out of the default development stack. Plan a replayable Kafka consumer with event ID deduplication and a backfill source for history older than Kafka retention.

## Proposed transfer flow

Kelto will implement [service-owned Saga orchestration](sagas.md) in Spring Boot 4.x. Transfer owns recovery for transfers. Credit owns loan issuance. Independent subscribers react to Kafka events. The following RPC names are provisional.

```mermaid
sequenceDiagram
    participant G as API Gateway
    participant T as Transfer
    participant L as Ledger
    participant K as Kafka
    participant C as Consumers
    G->>T: REST POST /v1/transfers with Idempotency-Key
    T->>T: Persist intent and validate prerequisites
    T->>L: gRPC PostBatch with operation ID
    alt Confirmed
        L-->>T: Posting ID and status
    else Timeout
        T->>L: gRPC GetPosting by operation ID
        L-->>T: Known status or unresolved
    end
    T-->>G: Confirmed, rejected or pending
    opt Confirmed state transition
        T-->>K: Publish transfer.completed.v1 from outbox
        K-->>C: Deliver event keyed by transfer ID
    end
```

1. Bind the idempotency key to caller and request content. Reuse returns the existing result. A conflicting payload is rejected.
2. Transfer obtains account eligibility, a versioned fee quote and a fraud assessment. On missing mandatory checks, hold the request for review or retry. Never interpret a timeout as approval.
3. Ledger owns spendable balances. Atomically enforce funds, currency balance and unique operation ID. A lost reply leaves Transfer pending until reconciliation. Repeat only with the same operation ID and payload.
4. Save the confirmed transfer state and its outbox record together. A publisher retries delivery. Notification, analytics and realtime consumers deduplicate by event ID. A failed notification cannot reverse a posting.
5. Propagate trace IDs across requests and events. Keep tokens and customer profiles out of event payloads. Version contracts under [contracts](../contracts) when the interfaces are agreed.
