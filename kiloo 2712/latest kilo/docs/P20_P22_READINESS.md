# p20-p22 Readiness Checklist / Runbook

## p20 — Live Cutover (Steps 112-125)
- [ ] Push `v1.0.0` tag + `main` to origin (human authorization required)
- [ ] Build Docker images on live host with `--no-cache` and pinned base digests
- [ ] Record image ID + digest in `.artifacts/p19_build.json`
- [ ] Run trivy/grype CVE scan on built images; patch or waive CRITICAL
- [ ] Execute production DB migration (forward-only, idempotent)
- [ ] Verify `/healthz` and `/readyz` return 200 on live host
- [ ] Switch ingress traffic to new deployment (blue-green or rolling)
- [ ] Verify TLS certificate chain + HSTS on live endpoint
- [ ] Verify Object Lock bucket retention on live R2/S3
- [ ] Confirm `ADMIN_ATTESTATION_KEY` provisioned and non-exportable

## p21 — Post-Launch Stabilization (Steps 126-138)
- [ ] Monitor error rates, latency p95/p99 for 24h
- [ ] Verify SLA: no paper requests past Day-30 without resolution
- [ ] Verify Day-25 overdue alerts fire correctly
- [ ] Check audit chain integrity (run `verify_audit_chain.py` daily)
- [ ] Verify Object Lock immutability (attempt deletion, expect 403)
- [ ] Monitor disk usage > 10% free
- [ ] Verify backup/restore drill on live DB
- [ ] Check `run_ledger.jsonl` monotonicity

## p22 — Day-2 Handover (Steps 139-150)
- [ ] Produce Day-2 handover document with live host access details
- [ ] Document rollback procedure (`scripts/rollback_plan.sh`)
- [ ] Verify rollback from v1.0.0 to v1.0.0-rc2 works
- [ ] Transfer on-call rotation and alert routing
- [ ] Confirm no-push hold lifted (or re-established for v1.0.1)
- [ ] Archive p19-p22 artifacts to `.artifacts/`
- [ ] Final sign-off from human operator

## Rollback Procedure
1. Revert ingress to previous image tag
2. Restore DB from last verified backup
3. Verify `/healthz` + `/readyz`
4. Re-run `verify_audit_chain.py`
5. Notify stakeholders

---
*Generated for machinery-vault. Do NOT push tags or execute live migrations without explicit human authorization.*
