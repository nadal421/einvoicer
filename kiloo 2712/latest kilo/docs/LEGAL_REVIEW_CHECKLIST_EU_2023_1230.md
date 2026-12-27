# Legal Review Checklist — Regulation (EU) 2023/1230

Intended for qualified legal counsel reviewing machinery-vault release artifacts.
All items tagged `DRAFT - REQUIRES HUMAN SIGN-OFF` must be countersigned before publication.

## 1. Liability Disclaimers
- [ ] All AI-generated remediation text carries `DRAFT - REQUIRES QUALIFIED HUMAN SIGN-OFF`.
- [ ] Pricing/offer copy states "subject to legal review; not a binding offer until countersigned."
- [ ] VAT excluded for EU/DE customers is clearly stated.
- [ ] No warranty of regulatory compliance is implied by tool output; manual verification required.

## 2. Offer Copy (Migration Pack & Vault Tiers)
- [ ] Tier prices (Migration Pack, Starter Vault €29/mo, Growth Vault €79/mo) are accurate and current.
- [ ] DE/EN pricing copy contains no contradictory SLA promises.
- [ ] Paper-request SLA consistently stated as 30 days with Day-25 alert rule.
- [ ] 10-year retention claim matches `retention_until` (+10 years from published_at).

## 3. Paper-Request SLA (30 Days)
- [ ] `paper_request_due_at` defaults to `requested_at + 30 days`.
- [ ] Status enum includes `OPEN`, `DISPATCHED`, `OVERDUE`.
- [ ] Day-25 approaching-overdue alert rule is implemented and tested.
- [ ] Idempotency keys prevent duplicate paper-request submissions.

## 4. Retention Obligations (10 Years)
- [ ] `manual_releases.retention_until` defaults to `published_at + 10 years`.
- [ ] `declarations_of_conformity` retain `content_sha256` and `issued_at`.
- [ ] Object Lock (WORM) retention enforced at bucket level for stored manuals.
- [ ] Backup/restore drill verifies 10-year retention export capability.

## 5. Immutable Audit Trail
- [ ] `manual_releases` and `audit_events` append-only triggers reject UPDATE/DELETE.
- [ ] `run_ledger.jsonl` is append-only; stage entries never modified/deleted.
- [ ] SHA-256 content digests enforced on upload and verified on download.
- [ ] `correlation_id` propagated API → worker → audit_events for traceability.

## 6. Attestation & Sign-Off
- [ ] `ADMIN_ATTESTATION_KEY` required to publish any release containing DRAFT remediation text.
- [ ] Attestation signatures bind to `(release_id, artifact_sha256, rule_version, timestamp)`.
- [ ] Replay across releases is rejected.
- [ ] Key rotation invalidates prior `WEBHOOK_SECRET` / `ADMIN_ATTESTATION_KEY` values.

## 7. Secret & PII Hygiene
- [ ] No `.env` files committed (only `.env.prod.example` template).
- [ ] No private keys, tokens, or credentials in repository.
- [ ] No PII or secrets in application logs, error responses, or `.artifacts/` outputs.
- [ ] TLS termination configured with certs ≥ 30 days validity.

## 8. Incident Readiness
- [ ] Incident response playbook covers compromised attestation key, failed WORM lock, leaked webhook secret.
- [ ] Key-rotation procedure tested and documented.
- [ ] Rollback path to `v1.0.0-rc2` documented in `docs/LAUNCH_RUNBOOK.md`.

## Sign-Off
Reviewer: ____________________  Date: ____________  Regulation: EU 2023/1230
Outcome: ☐ Approved  ☐ Rejected  ☐ Approved with conditions
