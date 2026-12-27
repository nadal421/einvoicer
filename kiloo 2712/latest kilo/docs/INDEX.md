# Index — machinery-vault v1.0.0-rc2

All runbooks, checklists, legal templates, and verification scripts.  
Root: `C:\Users\Administrator\Desktop\Work\kiloo 2712\latest kilo`

---

## Runbooks

| Doc | Path | Purpose |
|-----|------|---------|
| Launch Runbook | `docs/LAUNCH_RUNBOOK.md` | Production launch procedure |
| Incident Response Playbook | `docs/INCIDENT_RESPONSE_PLAYBOOK.md` | Incident response workflow |

## Checklists

| Doc | Path | Purpose |
|-----|------|---------|
| Security Checklist | `docs/SECURITY_CHECKLIST.md` | Security control verification |
| Legal Review Checklist (EU 2023/1230) | `docs/LEGAL_REVIEW_CHECKLIST_EU_2023_1230.md` | EU 2023/1230 legal attestation |
| Live Host Checklist | `docs/LIVE_HOST_CHECKLIST.md` | Live host provisioning items |
| Run Ledger | `docs/RUN_LEDGER.md` | Release ledger summary |

## Legal Templates

| Doc | Path | Purpose |
|-----|------|---------|
| EU 2023/1230 Legal Review Checklist | `docs/LEGAL_REVIEW_CHECKLIST_EU_2023_1230.md` | Liability, offer copy, 30-day SLA, 10-yr retention, immutability, attestation, secret/PII hygiene |

## Policy & Baseline Docs

| Doc | Path | Purpose |
|-----|------|---------|
| Retention Policy | `docs/RETENTION_POLICY.md` | Data retention rules |
| Reliability Baselines | `docs/RELIABILITY_BASELINES.md` | SLA/SLO targets |
| API Reference | `docs/API.md` | API endpoint reference |
| Schema | `docs/SCHEMA.md` | Database schema |
| Storage | `docs/STORAGE.md` | Storage adapter / WORM |
| Localization | `docs/LOCALIZATION.md` | i18n parity (DE/EN/FR/IT/ES) |
| Pricing | `docs/PRICING.md` | Billing plans |
| Architecture | `docs/ARCHITECTURE.md` | System architecture |

## Verification Scripts

| Script | Path | Purpose |
|--------|------|---------|
| Dry-run deploy sequence | `scripts/dryrun_deploy_sequence.py` | p18 end-to-end dry-run deploy (5 steps) |
| Validate prod config | `scripts/validate_prod_config.py` | Compose/nginx/smoke/attestation validation |
| Verify audit chain | `scripts/verify_audit_chain.py` | Fail-closed audit chain / ledger monotonicity |
| Restore drill | `scripts/restore_drill.py` | Backup + restore hash-verified drill |
| Scan secrets | `scripts/scan_secrets.py` | Repo secret/PII/credential scan |
| Generate attestation pack | `scripts/generate_attestation_pack.py` | JSON+Markdown attestation pack bundle |
| Export release provenance | `scripts/export_release_provenance.py` | Release provenance export |
| Chaos DB restore | `scripts/chaos_db_restore.py` | Fail-closed on corrupt DB schema |
| Stress worker | `scripts/stress_worker.py` | Worker stress / resilience test |
| Perf benchmark | `scripts/perf_benchmark.py` | Performance benchmark |
| Preflight env | `scripts/preflight_env.py` | Environment preflight check |
| Verify TLS bundle | `scripts/verify_tls_bundle.py` | TLS certificate verification |
| Verify R2 WORM config | `scripts/verify_r2_worm_config.py` | R2 Object Lock WORM config |
| Check disk & perms | `scripts/check_disk_and_perms.py` | Disk/permissions check |
| Test alert webhook | `scripts/test_alert_webhook.py` | Alert webhook delivery test |
| Backup DB | `scripts/backup_db.sh` | Encrypted off-site DB backup |
| Smoke prod | `scripts/smoke_prod.sh` | Production smoke test |
| Local gate | `scripts/local_gate.py` | Local AI gate harness |
| Self review | `scripts/self_review.py` | Local-AI self-review loop |

## Release Artifacts

| Artifact | Path | Purpose |
|----------|------|---------|
| Release Notes | `RELEASE_NOTES_v1.0.0.md` | v1.0.0 release notes |
| Go/No-Go | `GO_NOGO_v1.0.0.md` | Human sign-off tracking (9 items) |
| SHA256SUMS | `SHA256SUMS.v1.0.0-rc2.txt` | Production file digests (61 files) |
| Final Handoff | `FINAL_HANDOFF_v1.0.0-rc2.md` | Handoff package index |
| Dry-run output | `.artifacts/p18_dryrun.json` | p18 dry-run deploy sequence result |
| Test results | `.artifacts/p18_tests.txt` | Test pass counts (136 passed) |
| Run ledger | `.artifacts/run_ledger.jsonl` | Monotonic release ledger (p01–p18) |
| Handover reviews | `.artifacts/handover_reviews.jsonl` | Review verdicts + waivers |
| Last gate | `.artifacts/last_gate.json` | Latest local_gate result |
| Gate log | `.artifacts/gate.log` | Gate log history |

## Production Source Files (61, covered by SHA256SUMS)

- `packages/api/src/routes.py`, `packages/api/src/sla.py`
- `packages/api/tests/test_api.py`, `packages/api/tests/test_sla.py`
- `packages/billing/src/billing.py`, `packages/billing/tests/test_billing.py`
- `packages/db/migrations/001_init.sql`, `packages/db/src/repository.py`, `packages/db/tests/test_db.py`
- `packages/gap/src/attestation.py`, `packages/gap/src/engine.py`, `packages/gap/src/worker.py`
- `packages/gap/tests/test_attestation.py`, `packages/gap/tests/test_attestation_binding.py`, `packages/gap/tests/test_gap.py`, `packages/gap/tests/test_worker.py`
- `packages/i18n/src/parity.py`, `packages/i18n/tests/test_i18n.py`
- `packages/shared/src/env.ts`, `packages/shared/src/index.ts`, `packages/shared/tests/env.test.ts`
- `packages/shared_py/src/logging.py`
- `packages/storage/src/adapter.py`, `packages/storage/src/object_lock.py`
- `packages/storage/tests/test_object_lock.py`, `packages/storage/tests/test_storage.py`
- `apps/api/Dockerfile.prod`, `apps/api/src/main.ts`
- `apps/web/public/index.html`, `apps/web/src/main.ts`
- `docker-compose.yml`, `nginx/default.conf`, `.env.prod.example`
- `Makefile`, `package.json`, `tsconfig.base.json`

## Test Files (root tests/)

| Test | Path | Purpose |
|------|------|---------|
| API fuzz / SSRF / 308 | `tests/test_api_fuzz.py` | API fuzz, SSRF guard, 308 redirect |
| Backup log | `tests/test_backup_log.py` | Backup log verification |
| Disk full | `tests/test_disk_full.py` | Disk-full / DB unavailable fail-closed |
| Gate | `tests/test_gate.py` | Local gate test |
| Key rotation | `tests/test_key_rotation.py` | Attestation key rotation |
| No secrets leak | `tests/test_no_secrets_leak.py` | Secret/PII leak check |
| Object lock concurrency | `tests/test_object_lock_concurrency.py` | WORM concurrency |
| Readyz failures | `tests/test_readyz_failures.py` | /readyz failure modes |
| SLA alert | `tests/test_sla_alert.py` | SLA alerting |
| SLA boundaries | `tests/test_sla_boundaries.py` | SLA Day-25/30 boundaries |
| SLA consistency | `tests/test_sla_consistency.py` | SLA/SQL schema consistency |
| Verify audit chain | `tests/test_verify_audit_chain.py` | Audit chain unit tests |
| Worker resilience | `tests/test_worker_resilience.py` | Worker resilience / dead-letter / shutdown |
| R2 WORM | `tests/verify_r2_worm_tests.py` | R2 WORM tests |
| Preflight env tests | `tests/preflight_env_tests.py` | Env preflight tests |

## Root Config

| File | Path | Purpose |
|------|------|---------|
| Package manifest | `package.json` | Node workspace config |
| TypeScript base | `tsconfig.base.json` | TS project references |
| Makefile | `Makefile` | bootstrap/gate/test/audit-all targets |
| Git ignore | `.gitignore` | Exclude rules |

---

**Generated:** 2026-12-27 (p18-release-freeze)  
**Maintained by:** Release engineering
