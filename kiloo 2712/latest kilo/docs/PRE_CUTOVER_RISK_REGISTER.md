# Pre-Cutover Risk Register — machinery-vault v1.0.0

## Remaining Blockers (REQUIRES_HUMAN_ON_LIVE_HOST)

| # | Risk | Severity | Status | Owner | Mitigation |
|---|------|----------|--------|-------|------------|
| 1 | TLS certificates not provisioned on live host | HIGH | Open | Infra | Provision /etc/tls/fullchain.pem + privkey.pem, verify expiry >30d |
| 2 | R2 Object Lock bucket not provisioned | HIGH | Open | Infra | Create bucket machinery-vault-worm, enable COMPLIANCE mode, 10y retention |
| 3 | ADMIN_ATTESTATION_KEY not provisioned | HIGH | Open | Security | Generate non-exportable KMS key, record fingerprint in GO_NOGO |
| 4 | Alert webhook endpoint not configured | MEDIUM | Open | Ops | Set OVERDUE_ALERT_WEBHOOK, test synthetic alert delivery |
| 5 | Docker images not built on live host | HIGH | Open | DevOps | Build with --no-cache, pinned base digests, record image ID/digest |
| 6 | AI review not completed (prior offline waiver) | MEDIUM | Open | QA | Complete review with named human reviewer, record in handover_reviews |
| 7 | v1.0.0 not pushed to origin | HIGH | Open | Release | Push tag + main after all above closed (human authorization) |
| 8 | No production DB migration executed | HIGH | Open | DBA | Run forward migration, verify schema, test rollback |
| 9 | No live traffic cutover performed | HIGH | Open | SRE | Blue-green or rolling cutover, verify healthz/readyz |
| 10 | Read-only rootfs not implemented in Dockerfile | LOW | Open | DevOps | Add read_only: true + tmpfs mounts in compose |
| 11 | CVE scan not performed on built images | MEDIUM | Open | Security | Run trivy/grype on live-host built images |
| 12 | GPG/cosign signing not performed | MEDIUM | Open | Security | Sign SHA256SUMS + image digests with KMS key |

## Auto-Verified (No Blockers)

| Item | Status | Evidence |
|------|--------|----------|
| Secrets scan | AUTO_VERIFIED | scan_secrets.py: SECRET_SCAN_OK |
| Legal EU 2023/1230 | AUTO_VERIFIED | LEGAL_REVIEW_CHECKLIST_EU_2023_1230.md |
| No-push hold | AUTO_VERIFIED | v1.0.0 untagged until authorized, now tagged locally only |
| Test suite | AUTO_VERIFIED | 136 passed, 0 failed, 0 warnings |
| Audit chain | AUTO_VERIFIED | verify_audit_chain: monotonic, no gaps |
| SHA256SUMS | AUTO_VERIFIED | 61/61 digests validate |
| Dry-run deploy | AUTO_VERIFIED | 5/5 steps pass |

## Go/No-Go Decision

**NO-GO for live traffic** until items 1-9 are closed with recorded evidence.
**GO for continued staging/development** — all automated checks pass.

---
*Generated 2026-12-28 for machinery-vault v1.0.0 pre-cutover review.*
