# Service-owned Saga orchestration

**Decision** · Implement the workflows in the owning Spring Boot 4.x services. The states and tests below are a design for implementation. No shared coordinator process or external workflow engine is required.

## Transfer

Start with a durable state machine in transfer-service. A transfer has one atomic financial step. Ledger posts both sides and fees in a single balanced batch. Splitting debit and credit into separate Saga steps would introduce a partial transfer.

| Current state | Observation | Durable action |
| --- | --- | --- |
| CHECKING | Mandatory checks pass | Freeze the posting payload and operation ID, commit POSTING before calling Ledger |
| CHECKING | Explicit denial | Commit REJECTED without posting |
| CHECKING | Missing result | Retry with backoff or escalate to REVIEW |
| POSTING | Confirmed posting | Save posting ID, COMPLETED and one outbox row together |
| POSTING | Durable final refusal for this ID | Commit REJECTED |
| POSTING | Timeout, lost reply or worker restart | Reconcile by operation ID before any replay |
| RECONCILING | Confirmed or definitively refused | Apply the corresponding terminal transition above |
| RECONCILING | Unknown or absent | Remain pending, retry lookup or replay identical command under the same ID |
| RECONCILING | Retry budget exhausted | Escalate to REVIEW and preserve the original operation ID |

On timeout persist RECONCILING. On recovery treat a previously claimed POSTING step as ambiguous even if the worker crashed before sending. A missing lookup can race an in-flight call. Ledger must enforce uniqueness and reject changed payloads for a reused ID. Persist definitive refusals so a delayed retry cannot turn a refusal into a debit. Review resumes lookup for ambiguous postings and cannot force a rejection without a definitive result.

Return HTTP 202 with transfer ID and status URL while unresolved. Clients can poll GET /v1/transfers/{id}. A repeated POST with the same caller and idempotency key returns the existing operation. Return 409 on a payload mismatch.

## Loan issuance

Use credit-service for the first multi-step Saga with compensation. Proposed sequence after approval:

1. Persist a draft agreement and repayment schedule together. Freeze terms before disbursement.
2. Request disbursement from Ledger with a stable operation ID. Reconcile ambiguous outcomes as for transfers.
3. On definitive refusal, compensate locally by voiding the draft and its schedule, retaining the audit trail. Make this transition idempotent.
4. On confirmation, activate the agreement and schedule with the posting reference and write the outbox event in one local transaction. If activation fails, recover forward from the confirmed posting. Escalate persistent failures for review.

After disbursement, any authorized reversal is a separate linked accounting operation. Never delete ledger entries or reverse funds because notification delivery failed.

## Recovery and concurrency

- Persist workflow ID, state, version, frozen command, operation ID, attempt count, next attempt time, lease expiry and last error category. Keep an append-only transition history.
- Claim due work with a conditional version update and bounded lease. Commit before the gRPC call. Accept the result only if the claim version still matches. Expired claims can be recovered by another replica. Ledger idempotency covers overlapping calls.
- Use bounded deadlines and exponential backoff with jitter. Surface pending age, retries and review counts to operators.
- Enforce one completion outbox row per workflow and event type. Publish the [Protobuf event](../contracts#kafka-wire-format) with a stable event ID. Each consumer records its deduplication key and local effect atomically. Use a provider idempotency key for external effects where supported.

## Failure tests for the first implementation

| Injection | Expected result |
| --- | --- |
| Two concurrent identical POSTs | One transfer and one posting batch |
| Ledger commits, reply is lost, Transfer restarts | Lookup recovers the posting, one completion outbox row |
| Lookup misses an in-flight request | No false rejection or second debit |
| Lease expires during RPC | Stale worker cannot overwrite the newer decision |
| Publisher crashes after Kafka acknowledgement | Repeated event ID, one local effect per consumer |
| Loan disbursement refused twice | Draft voided once |
| Credit crashes after disbursement | Same posting recovered, agreement activated once |
