# Retention Policy — machinery-vault (EU 2023/1230)

Maps data classes to retention durations and deletion rules. All retention is
immutable (WORM) where applicable; nothing is deleted before its retention
elapses.

## Data Classes

| Data class | Retention duration | Deletion rule | Notes |
|---|---|---|---|
| manual_releases | 10 years from `published_at` | Never deleted before `retention_until`; append-only trigger blocks UPDATE/DELETE | Content-addressed by SHA-256; new revisions create new snapshots |
| declarations_of_conformity | 10 years from `issued_at` | Append-only; retained for conformity evidence | Content SHA-256 stored |
| qr_redirects | Life of release + 10 years | Tied to referenced manual_release; not deleted while release retained | Redirect slug/locale resolution |
| paper_requests | 30 days SLA + 90 days after status change | Retained 90 days after OVERDUE/DISPATCHED for audit | Idempotency keys prevent duplicates |
| audit_events | 10 years | Append-only trigger blocks UPDATE/DELETE | Correlation_id propagated for traceability |
| run_ledger.jsonl | 10 years | Append-only JSONL; never truncated or rewritten | Pipeline stage audit trail |
| attestation packs | 10 years | Retained under `.artifacts/attestation_packs/` | Human sign-off evidence |
| backups (encrypted) | 10 years | Rotated after 10 years; restore-verification each run | AES-256 encrypted off-site |
| pilot proofs / diff examples | 10 years | Retained as launch evidence | Stored under `.artifacts/launch_proof/` |

## Deletion Rules
- No data class is deleted before its retention elapses.
- `manual_releases` and `audit_events` are protected by SQLite triggers rejecting any UPDATE/DELETE.
- Object Lock (S3/R2) enforces retention at the bucket level (COMPLIANCE/GOVERNANCE mode).
- After retention elapses, deletion requires explicit authorized request and re-verification of downstream references.

## Exceptions
- Legal hold may suspend deletion for any data class upon qualified counsel instruction.
- Incident response may preserve logs beyond retention for investigation (see `docs/INCIDENT_RESPONSE_PLAYBOOK.md`).
