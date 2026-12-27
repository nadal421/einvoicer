# Reliability Baselines — machinery-vault (p16)

Observed limits, throughput baselines, and recovery targets from p16 stress/chaos testing.

## Latency Baselines (p16 smoke benchmark, 1000 iterations)

| Route | p50 | p95 | p99 | Mean |
|---|---|---|---|---|
| GET /healthz | 0.1 µs | 0.1 µs | 0.1 µs | 0.08 µs |
| GET /readyz | 0.3 µs | 0.4 µs | 0.4 µs | 0.32 µs |
| GET /qr/:slug (308) | 0.7 µs | 0.7 µs | 0.8 µs | 0.7 µs |

All routes are pure-Python function calls (no HTTP server overhead). Sub-microsecond latency indicates no I/O in the hot path.

## Worker Resilience Baselines (AuditQueue)

| Metric | Value |
|---|---|
| Stress test jobs | 200+ mixed (cache hits, misses, retries, transient errors, duplicate keys) |
| Jobs processed under stress | 100% drained, zero lost, zero double-committed |
| Cache hit ratio (25 pre-populated of 200) | 12.5% |
| Terminal error rate (30% transient failure) | ~25% |
| Max retries before dead-letter | Configurable, default 3 |
| Concurrent submitters (no key collision) | 200 threads, 50 unique keys |
| Graceful shutdown (KeyboardInterrupt) | In-flight job requeued, zero partial state |

## Cache Key Safety

| Property | Result |
|---|---|
| Different rule_version → different key | Pass |
| Different model_id → different key | Pass |
| Different correlation_id → different key | Pass |
| Concurrent submit, no collision | Pass (200 threads) |

## SLA Boundary Baselines

| Day offset | Status | Classification |
|---|---|---|
| Day 24 (due in 6 days) | Not overdue, not approaching | — |
| Day 25 (due in 5 days) | Not overdue, approaching | Alert |
| Day 26 (due in 4 days) | Not overdue, approaching | Alert |
| Day 29 (due in 1 day) | Not overdue, approaching | Alert |
| Day 30 (due now) | Overdue | Escalate |
| Day 31 (due 1 day ago) | Overdue | Escalate |

Note: `(due - now).days` uses integer days, so 5 days + 23h59m59s still classifies as approaching (`.days == 5`).

## Disk / Readiness Baselines

| Condition | readyz() status |
|---|---|
| Default (no db, no env check) | 200 ready |
| DB unavailable | 503 not ready (db=fail) |
| Disk < 10% free | 503 not ready (disk=low) |
| Critical env vars missing | 503 not ready (env=missing) |
| All checks pass | 200 ready |

Critical env vars: DATABASE_URL, R2_ENDPOINT, WEBHOOK_SECRET, ENCRYPTION_KEY.

## Chaos DB Restore Baselines

| Scenario | Result |
|---|---|
| Healthy backup | PASS (restore verified) |
| Corrupted backup (bit-flipped) | FAIL-REJECTED (integrity check) |
| Truncated backup file | FAIL-REJECTED (malformed DB) |
| Missing append-only triggers | FAIL-REJECTED (trigger check) |

All failure modes are fail-closed: no silent pass on corrupted input.

## Object Lock (WORM) Baselines

| Scenario | Result |
|---|---|
| Overwrite locked object | Rejected (WORM retention lock) |
| Delete locked object | Rejected (WORM retention lock) |
| Concurrent overwrite/delete (50 threads) | All rejected, object intact |
| Partial temp files after concurrent ops | None |

## Recovery Targets (RTO / RPO)

| Metric | Target | Basis |
|---|---|---|
| RTO (Recovery Time Objective) | < 15 min | Backup restore drill + integrity check |
| RPO (Recovery Point Objective) | < 1 hour | Encrypted off-site backup frequency |
| Backup verification | Every run | restore_drill.py validates schema, counts, triggers |
| Restore verification | Hash-checked | SHA-256 of backup vs restore |

## Known Limits

- `AuditQueue._call_ai` retries internally (`max_retries` attempts) before `process_one` requeues; total attempts per job can reach `max_retries × max_retries`
- `readyz()` disk check skipped on platforms without `os.statvfs` (Windows)
- SLA boundary uses integer `.days` truncation (5d23h59m59s == 5 days)
- `resolve_redirect` SSRF guard operates on slug strings only; full URL validation happens at ingress
