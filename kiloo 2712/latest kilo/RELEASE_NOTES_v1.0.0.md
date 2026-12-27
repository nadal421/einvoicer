# Release Notes — machinery-vault v1.0.0-rc2

**Tag:** `v1.0.0-rc2` (local only — `v1.0.0` not yet created)  
**Branch:** `main` (9 commits ahead of `origin/main`)  
**Date:** 2026-12-27  
**Promotion target:** `v1.0.0-rc2` → `v1.0.0` (awaits explicit human authorization)  
**Docker build:** not performed (no Docker daemon in runner — config validated dry-run only)

---

## 1. Features (p01–p18)

### p01–p11: Foundation
- Scaffold, DB schema (7 tables, append-only triggers), storage adapter, gap engine (2006/42/EC), i18n parity (DE/EN/FR/IT/ES), QR API, UI dashboard, billing plans, release tooling.

### p12 — Prod Launch
- Production Dockerfile (`apps/api/Dockerfile.prod`), `docker-compose.yml` (web/api/db/worker/ingress), nginx TLS termination + 308 QR redirects + rate limiting + security headers.
- `packages/storage/src/object_lock.py` — WORM Object Lock with `retention_until` (+10y default).
- `packages/gap/src/worker.py` — async audit queue with cache, retry, dead-letter, graceful shutdown.
- `packages/gap/src/attestation.py` — HMAC-bound human sign-off attestation lock for DRAFT releases.
- `packages/api/src/sla.py` — 30-day SLA, Day-25 overdue, disk/health checks.
- `packages/api/src/routes.py` — rate limiting, SSRF guard, webhook signature + idempotency, `correlation_id` echo.
- Encrypted off-site DB backup + restore drill (`scripts/backup_db.sh`, `scripts/smoke_prod.sh`).
- `.env.prod.example` — fail-fast production env template.

### p13 — Release Ready
- 9 human sign-off items tracked (TLS, Object Lock, secrets, attestation key, alerts, Docker build, AI review, EU 2023/1230 legal review, no-push hold).
- 25/25 tests green; gate pass:true.

### p14 — Live Host Prep
- TLS bundle verification, R2 WORM config, disk/perms check, alert webhook test, env preflight.
- Local-AI self-review waived (offline) — `WAIVER_LOCAL_AI_OFFLINE`.

### p15 — Governance (EU 2023/1230 Legal Attestation)
- `docs/LEGAL_REVIEW_CHECKLIST_EU_2023_1230.md` — liability, offer copy, 30-day SLA, 10-yr retention, immutability, attestation, secret/PII hygiene.
- `docs/RETENTION_POLICY.md` — retention rules.
- `scripts/generate_attestation_pack.py` — JSON+Markdown attestation pack bundle.
- `scripts/verify_audit_chain.py` — fail-closed audit chain verification.
- `packages/api/src/routes.py` — `correlation_id` propagation through audit events.
- `packages/storage/src/object_lock.py` — `rule_version` metadata on locked objects.
- DB append-only trigger tests; SLA consistency tests; key rotation tests; no-secrets-leak test.
- 88 tests pass.

### p16 — Resilience
- `scripts/stress_worker.py` — stress test (processed=226, cached=149, terminal_errors=51, queue_drained=True, zero lost/double-committed).
- `tests/test_worker_resilience.py` — cache key collision, dead-letter max-retry, graceful shutdown requeue, no partial commit.
- `scripts/chaos_db_restore.py` — fail-closed on corrupted/malformed/truncated/missing trigger schema.
- `tests/test_disk_full.py` — disk low/ok/unknown, DB unavailable fail, no truncated output.
- `packages/shared_py/src/logging.py` — structured JSON logger with PII/secret redaction.
- 117 tests pass.

### p17 — Observability
- (continued from prior prompt; verified in run_ledger chain)

### p18 — Release Freeze
- `scripts/dryrun_deploy_sequence.py` — end-to-end dry-run deploy (all steps pass).
- `RELEASE_NOTES_v1.0.0.md`, `SHA256SUMS.v1.0.0-rc2.txt`, `GO_NOGO_v1.0.0.md`, `FINAL_HANDOFF_v1.0.0-rc2.md`, `docs/INDEX.md`.
- Full test suite: 136 passed (133 Python + 3 JS), 0 failed.
- Secret scan: clean.

---

## 2. Security Controls

| Control | Implementation |
|---------|---------------|
| Transport encryption | nginx TLS termination (443), HSTS, HTTP→HTTPS redirect, `server_tokens off` |
| Object immutability | S3/R2 Object Lock WORM, `retention_until` +10y, append-only DB triggers |
| SSRF protection | URL-encoded + private-IP/loopback/link-local guard on QR redirect slugs |
| Webhook integrity | HMAC-SHA256 signature verification + idempotency keys |
| Attestation | HMAC-bound human sign-off for DRAFT releases (`ADMIN_ATTESTATION_KEY`) |
| Rate limiting | Per-client/IP zones (api/webhook/qr), nginx `limit_req_zone` |
| Secret hygiene | `scan_secrets.py` — no committed secrets, `.env.prod.example` template only |
| Structured logging | JSON lines with `correlation_id`, PII/secret key redaction |
| Security headers | HSTS, nosniff, Referrer-Policy, Cache-Control immutable on QR |
| Non-root containers | `user` + `restart: unless-stopped` + CPU/memory limits on all compose services |

---

## 3. Verification Highlights (p12–p18)

| Step | Check | Result |
|------|-------|--------|
| p12 | `validate_prod_config.py` (compose/nginx/smoke/attestation) | pass |
| p13 | `restore_drill.py` (backup + restore hash-verified) | pass |
| p15 | `verify_audit_chain.py` (monotonic ledger, no gaps) | pass |
| p15 | `generate_attestation_pack.py` (JSON + MD bundle) | pass |
| p16 | `stress_worker.py` (queue drained, zero lost/double-commit) | pass |
| p16 | `chaos_db_restore.py` (fail-closed on corrupt schema) | pass |
| p18 | `dryrun_deploy_sequence.py` (5/5 steps pass) | pass |
| p18 | Full test suite | 136 passed, 0 failed |
| p18 | Secret scan (`scan_secrets.py`) | clean |

---

## 4. Known Waivers & Exclusions

| Waiver | Detail |
|--------|--------|
| `WAIVER_LOCAL_AI_OFFLINE` | Local AI at `http://127.0.0.1:1235/v1` unreachable (timeout). Self-review skipped; operational waiver recorded in `handover_reviews.jsonl`. Human sign-off required. |
| No Docker daemon | Compose build validated via dry-run config only; `v1.0.0` image not built. |
| No live R2 bucket | Object Lock config present; real bucket credentials not provisioned. |
| No TLS certs (prod) | nginx references `/etc/tls` mount; certs must be provisioned on live host. |
| No SMTP/alert webhook | Alert webhook config present; live endpoint not configured. |
| `ADMIN_ATTESTATION_KEY` | Not provisioned; required for live DRAFT release attestation. |
| `v1.0.0` not tagged | Tag creation blocked pending explicit human authorization (this release freeze). |
| No push | Nothing pushed to `origin/main`; `v1.0.0-rc2` tag exists locally only. |

---

## 5. Artifacts

- `.artifacts/p18_dryrun.json` — dry-run deploy sequence output
- `.artifacts/p18_tests.txt` — test pass counts (136 passed)
- `.artifacts/run_ledger.jsonl` — monotonic release ledger (p01–p18)
- `.artifacts/handover_reviews.jsonl` — review verdicts + waivers
- `SHA256SUMS.v1.0.0-rc2.txt` — digest of all production files
- `GO_NOGO_v1.0.0.md` — human sign-off tracking (9 items)
- `FINAL_HANDOFF_v1.0.0-rc2.md` — handoff package index
- `docs/INDEX.md` — runbook/checklist/script index

---

## 6. Go/No-Go

**Status: NO-GO pending human authorization.**

`v1.0.0` must NOT be tagged, built, or deployed until explicit human confirmation is given. See `GO_NOGO_v1.0.0.md` for the 9 sign-off items, each marked `AUTO_VERIFIED` or `REQUIRES_HUMAN_ON_LIVE_HOST`.
