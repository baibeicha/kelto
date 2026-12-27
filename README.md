# Kelto

Kelto is a digital banking simulator for studying how payments, economic scenarios and predictive models interact. It uses synthetic customers, simulated balances and testnet assets only.

**Status** · Architecture and repository scaffold. The 29 application components are design briefs. The [local infrastructure](infra) includes a Consul sandbox and a discovery smoke test.

## Microservices

Each service owns its state and exposes versioned contracts. Each directory is intended to build and deploy independently. For local multi-service development, [Consul](infra) provides service discovery and non-secret configuration. [Architecture](docs/architecture.md) covers Kubernetes, network boundaries and a proposed transfer flow. The [BFF](docs/identity.md) serves the React builds and forwards browser API calls to the gateway. The gateway proxies REST requests to client-facing endpoints. Synchronous service calls use gRPC with Protobuf. Events use Protobuf over Apache Kafka in KRaft mode. [Storage](docs/architecture.md#storage) uses one PostgreSQL instance with service-owned databases and one standalone Redis instance for local development. ClickHouse is deferred. [Infrastructure decisions](docs/architecture.md#infrastructure-decisions) cover HashiCorp Vault, local file secrets, SeaweedFS and single-container Grafana OTel LGTM for development.

### Banking · Java and Spring Boot 4.x

| Component | Planned stack | Responsibility |
| --- | --- | --- |
| [customer-service](services/customer-service) | Java · Spring Boot 4.x | Customer profiles and contact preferences |
| [account-service](services/account-service) | Java · Spring Boot 4.x | Account ownership and lifecycle |
| [ledger-service](services/ledger-service) | Java · Spring Boot 4.x | Double-entry postings and authoritative balances |
| [transfer-service](services/transfer-service) | Java · Spring Boot 4.x | Internal transfers and operation status |
| [payment-service](services/payment-service) | Java · Spring Boot 4.x | Merchant payments, refunds and recurring instructions |
| [card-service](services/card-service) | Java · Spring Boot 4.x | Virtual card lifecycle and spending controls |
| [credit-service](services/credit-service) | Java · Spring Boot 4.x | Loan agreements and repayment schedules |
| [deposit-service](services/deposit-service) | Java · Spring Boot 4.x | Term deposits and interest accrual |
| [tariff-service](services/tariff-service) | Java · Spring Boot 4.x | Versioned fees and product pricing |
| [organization-service](services/organization-service) | Java · Spring Boot 4.x | Business profiles and delegated permissions |

### Platform and simulation · Go and Flecta

| Component | Planned stack | Responsibility |
| --- | --- | --- |
| [sso-service](services/sso-service) | Go · Flecta | Single sign-on and identity lifecycle |
| [bff-service](services/bff-service) | Go · Flecta | Serve compiled React portals and manage browser sessions as an OIDC client |
| [api-gateway](services/api-gateway) | Go · Flecta | Request routing and edge policies |
| [egress-service](services/egress-service) | Go · Flecta · TrectaCore | Controlled outbound calls to approved external providers |
| [economy-service](services/economy-service) | Go · Flecta | Reproducible simulations of households and businesses |
| [crypto-service](services/crypto-service) | Go · Flecta | Testnet asset operations |
| [blockchain-indexer](services/blockchain-indexer) | Go · Flecta | Testnet observations and confirmations |
| [market-data-service](services/market-data-service) | Go · Flecta | Price feeds and historical quotes |
| [exchange-service](services/exchange-service) | Go · Flecta | Currency conversion quotes |
| [notification-service](services/notification-service) | Go · Flecta | Delivery of simulated customer notifications |
| [realtime-service](services/realtime-service) | Go · Flecta | Live updates for connected clients |
| [audit-service](services/audit-service) | Go · Flecta | Audit history for business and operator actions |
| [scheduler-service](services/scheduler-service) | Go · Flecta | Scheduled triggers and retries |

### Machine learning · Python

| Component | Planned stack | Responsibility |
| --- | --- | --- |
| [scoring-service](services/scoring-service) | Python · FastAPI | Simulated credit risk estimates |
| [fraud-service](services/fraud-service) | Python · FastAPI | Transaction risk scoring |
| [forecasting-service](services/forecasting-service) | Python · FastAPI | Expense and volatility forecasts |
| [analytics-service](services/analytics-service) | Python · FastAPI | Financial and simulation analytics |
| [recommendation-service](services/recommendation-service) | Python · FastAPI | Personalized product suggestions |
| [ml-training](services/ml-training) | Python · batch worker | Offline training and evaluation jobs |

## Applications and shared resources

- [Web](apps/web) — React and TypeScript customer portal.
- [Operations](apps/ops) — separate React and TypeScript interface for operators.
- [Contracts](contracts) — Protobuf event example and layout for OpenAPI and gRPC definitions.
- [Infrastructure](infra) — local Consul setup and verification.
- [Build and operations](docs/architecture.md#build-and-operations) — Gradle Kotlin DSL, go.work, GitHub Actions and OpenTelemetry.

## First milestones

1. Build the reusable OAuth authorization server and OIDC provider extension in Flecta. Integrate it into Kelto SSO and connect the Go BFF. Register the two applications as separate OpenID Connect clients. Test single sign-on, role restrictions and logout. Each API evaluates RBAC and ABAC locally. Follow the [identity and onboarding plan](docs/identity.md).
2. Transfer simulated funds between accounts. Transfers submits one posting request to Ledger with a stable operation ID. Ledger commits balanced entries atomically in one database transaction. A retry after a timeout must return the original result without duplicating entries.
3. Replay a seeded economic scenario through the service APIs and compare model predictions against a baseline using a chronological split.
