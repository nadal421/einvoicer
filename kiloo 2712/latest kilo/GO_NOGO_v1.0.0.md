# GO/NO-GO — machinery-vault v1.0.0

**Target:** promote `v1.0.0-rc2` → `v1.0.0`  
**Status:** NO-GO pending explicit human authorization  
**Date:** 2026-12-27  
**Constraint:** `v1.0.0` must NOT be tagged, built, or deployed without human confirmation.

---

## 9 Original p13 Human Sign-Off Items

| # | Item | Status | Evidence | Blocker |
|---|------|--------|----------|---------|
| 1 | TLS certificates (prod) | REQUIRES_HUMAN_ON_LIVE_HOST | nginx references `/etc/tls` mount; certs not provisioned | Prod TLS certs must be installed on live host |
| 2 | Object Lock | REQUIRES_HUMAN_ON_LIVE_HOST | `packages/storage/src/object_lock.py` + R2 endpoint env vars; real bucket not provisioned | R2 bucket credentials + retention config |
| 3 | Secrets | AUTO_VERIFIED | `scripts/scan_secrets.py` — SECRET_SCAN_OK, no findings | None |
| 4 | Attestation key | REQUIRES_HUMAN_ON_LIVE_HOST | `packages/gap/src/attestation.py` implemented; `ADMIN_ATTESTATION_KEY` not provisioned | Manual provisioning of ADMIN_ATTESTATION_KEY |
| 5 | Alerts | REQUIRES_HUMAN_ON_LIVE_HOST | Alert webhook config present; `scripts/test_alert_webhook.py` exists; live endpoint not configured | SMTP/alert webhook endpoint |
| 6 | Docker build | REQUIRES_HUMAN_ON_LIVE_HOST | `apps/api/Dockerfile.prod` + `docker-compose.yml` validated dry-run; no Docker daemon in runner | Build on Docker host |
| 7 | AI review | REQUIRES_HUMAN_ON_LIVE_HOST | `WAIVER_LOCAL_AI_OFFLINE` recorded (2 entries in handover_reviews.jsonl); local AI unreachable | Human sign-off required (operational waiver) |
| 8 | Legal EU 2023/1230 review | AUTO_VERIFIED | `docs/LEGAL_REVIEW_CHECKLIST_EU_2023_1230.md` complete | None |
| 9 | No-push hold | AUTO_VERIFIED | `v1.0.0` not tagged; nothing pushed to `origin/main`; tag `rc-2027-01-20` and `v1.0.0-rc2` local only | None |

## Status Summary

- **AUTO_VERIFIED:** 3 (secrets, legal EU 2023/1230 review, no-push hold)
- **REQUIRES_HUMAN_ON_LIVE_HOST:** 6 (TLS, Object Lock, attestation key, alerts, Docker build, AI review)

## Go/No-Go Decision

**NO-GO** — 6 of 9 items require human action on the live host.  
All AUTO_VERIFIED items pass. No ambiguously claimed items.

**To proceed to GO:** Human must:
1. Provision prod TLS certs at `/etc/tls`
2. Provision R2 bucket + Object Lock retention config
3. Provision `ADMIN_ATTESTATION_KEY`
4. Configure SMTP/alert webhook endpoint
5. Build Docker image on Docker host (`docker-compose.yml` config validated)
6. Confirm AI review waiver accepted (or restore local AI connectivity)

Then tag `v1.0.0`, build, and deploy.
