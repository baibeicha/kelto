# Kelto

Kelto is a digital banking simulator for studying how payments, economic scenarios and predictive models interact. It uses synthetic customers, simulated balances and testnet assets only.

**Status** · Architecture and repository scaffold. No services are runnable yet.

## Microservices

Each directory under `services/` is an independent deployment boundary with its own build, configuration and data ownership. Services communicate through versioned APIs or events. Only the owning service can write its data.

| Service | Planned stack | Responsibility |
| --- | --- | --- |
| [SSO](services/sso) | Go, Flecta | Identity provider, login, sessions and logout |
| [Accounts](services/accounts) | Java, Spring Boot | Account ownership, metadata and lifecycle |
| [Transfers](services/transfers) | Go | Transfer requests, idempotency, orchestration and status |
| [Ledger](services/ledger) | Java, Spring Boot, PostgreSQL | Double-entry postings and authoritative balances |
| [Economy](services/economy) | Go | Reproducible simulations of households and businesses |
| [Crypto](services/crypto) | Go | Testnet transactions and confirmation tracking |
| [ML](services/ml) | Python, FastAPI | Predictions, model versions and evaluation |

## Applications and shared resources

- [Web](apps/web) — React and TypeScript customer portal.
- [Operations](apps/ops) — separate React and TypeScript interface for operators.
- [Contracts](contracts) — OpenAPI documents and event schemas.
- [Infrastructure](infra) — local orchestration and deployment configuration.

## First milestones

1. Implement Kelto SSO as a standalone Go service using Flecta for HTTP routing, dependency injection and session management. Register the two applications as separate OpenID Connect clients. Test single sign-on, role restrictions and logout. Each API enforces its own authorization rules.
2. Transfer simulated funds between accounts. Transfers submits one posting request to Ledger with a stable operation ID. Ledger commits balanced entries atomically in one database transaction. A retry after a timeout must return the original result without duplicating entries.
3. Replay a seeded economic scenario through the service APIs and compare model predictions against a baseline using a chronological split.
