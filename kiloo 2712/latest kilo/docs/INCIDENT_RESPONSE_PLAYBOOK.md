# Incident Response Playbook — machinery-vault

Covers: compromised `ADMIN_ATTESTATION_KEY`, failed WORM lock, leaked `WEBHOOK_SECRET`,
and overdue Day-25 alerts. All actions require qualified human review.

## 1. Compromised ADMIN_ATTESTATION_KEY

### Detection
- Unauthorized attestation token used to publish DRAFT remediation.
- Alert on `require_attested` returning allowed for unknown release tuples.

### Response
1. Rotate `ADMIN_ATTESTATION_KEY` immediately in `.env.prod` and Docker secret.
2. Revoke all previously issued attestation tokens (clear `_attestations` / restart API).
3. Audit `audit_events` for attestation-related events under the old key.
4. Re-attest any pending DRAFT releases with the new key after legal review.
5. Notify legal counsel; assess whether any DRAFT content was improperly published.

### Verification
- `scripts/preflight_env.py .env.prod` passes with new key.
- Key-rotation test confirms old key rejected (see `tests/test_key_rotation.py`).

## 2. Failed WORM Lock (Object Lock)

### Detection
- `verify_r2_worm_config.py` reports Object Lock disabled or retention < 10 years.
- `object_lock.py` `put_object`/`delete_object` no longer raises on locked objects.

### Response
1. Stop writes to the affected bucket immediately.
2. Re-enable Object Lock with COMPLIANCE mode and 10-year (3650-day) retention.
3. Re-verify with `verify_r2_worm_config.py --mock-mode` then live check.
4. Confirm no objects were deleted/overwritten during the window (compare SHA-256 digests).
5. Restore from last known-good encrypted backup if integrity is in doubt.

## 3. Leaked WEBHOOK_SECRET

### Detection
- Unknown caller successfully posts to `OVERDUE_ALERT_WEBHOOK`.
- Alert webhook receives unsigned/invalid-payload posts.

### Response
1. Rotate `WEBHOOK_SECRET` in `.env.prod` and all alert consumers.
2. Re-sign all outbound webhook payloads with the new secret (`send_overdue_alert`).
3. Audit webhook delivery logs for unauthorized receipts.
4. Invalidate any cached signatures issued under the old secret.

## 4. Overdue Day-25 Alerts

### Detection
- `check_overdue()` returns items in `approaching` (due within 5 days of 30-day SLA).
- `paper_requests.status` remains `OPEN` past day 25.

### Response
1. List approaching/overdue paper requests via `check_overdue(conn)`.
2. Dispatch or escalate each paper request before day 30 SLA expiry.
3. Transition status to `DISPATCHED` upon shipment; `OVERDUE` after day 30.
4. Trigger `send_overdue_alert` to notify operations/webhook.
5. Document reason for any SLA breach in `audit_events`.

## 5. General Escalation
- All incidents: record in `audit_events` with `correlation_id`.
- Qualified legal counsel review for any EU 2023/1230 exposure.
- Rollback to `v1.0.0-rc2` if release integrity is in doubt (see `docs/LAUNCH_RUNBOOK.md`).
