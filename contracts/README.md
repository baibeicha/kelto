# Kelto contracts

Planned layout for the [transfer example](../docs/architecture.md#proposed-transfer-flow). Names below are illustrative.

| Path | Owner | Example |
| --- | --- | --- |
| `openapi/transfer/v1/` | Transfer | POST /v1/transfers and GET /v1/transfers/{id} |
| `proto/ledger/v1/` | Ledger | PostBatch and GetPosting |
| `events/transfer/v1/` | Transfer | transfer.completed.v1 |

Keep client DTOs, RPC messages and events separate. A private posting request can include accounting entries that clients cannot supply. A completion event carries the committed outcome and omits credentials and customer profiles.

## Proposed interoperability checks

- Reuse the same operation ID after an ambiguous RPC outcome. Check that the posting ID stays stable and entries exist once.
- Publish a fixture from Java and decode it in Go and Python without Java class headers. Include event ID, event type, occurrence time, transfer ID and trace context. Use the transfer ID as the Kafka key. Deduplicate by event ID per consumer.
- Represent fiat values in integer minor units with an explicit currency. Use decimal strings for JSON integers that may exceed JavaScript safe precision.
- Test old and new readers with additive changes. Reserve removed Protobuf field numbers and names.

Kafka event encoding remains open. See [Spring Boot Kafka support](https://docs.spring.io/spring-boot/4.0/reference/messaging/kafka.html) and [Spring Kafka serialization](https://docs.spring.io/spring-kafka/reference/kafka/serdes.html) for the distinction between record conversion and byte serialization.
