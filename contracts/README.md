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

## Kafka wire format

Kelto uses Protobuf for events. The initial convention is one message type per versioned topic, UTF-8 string keys and raw Protobuf values without a registry prefix. The topic identifies the event type and major version. Carry trace context in Kafka headers.

For `transfer.completed.v1`, use [TransferCompleted](events/transfer/v1/transfer_completed.proto). Validate non-empty IDs, a positive timestamp and agreement between the key and transfer_id before processing. Preserve event_id across outbox retries.

In Spring Boot 4.x use StringSerializer and StringDeserializer for keys and ByteArraySerializer and ByteArrayDeserializer for values. Send `event.toByteArray()` with KafkaTemplate<String, byte[]> and decode with `TransferCompleted.parseFrom(bytes)`. Go uses `proto.Unmarshal` and Python uses `TransferCompleted.FromString` on the same value. No custom Spring converter is required for this path.

Fixed test vector (hex) for event_id "e", transfer_id "t", posting_id "p" and occurred_at_unix_ms 1 with Kafka key "t":

```text
0a01651201741a01702001
```

Compare decoded fields across languages. Protobuf permits different field orderings.
 See [Spring Boot Kafka support](https://docs.spring.io/spring-boot/4.0/reference/messaging/kafka.html) and [Spring Kafka serialization](https://docs.spring.io/spring-kafka/reference/kafka/serdes.html) for the distinction between record conversion and byte serialization.
