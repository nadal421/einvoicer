# Live Host Deployment Checklist — machinery-vault v1.0.0-rc2

Run these commands on the live EU/DE Docker host. Do **not** tag `v1.0.0` or push without explicit human confirmation.

## Prerequisites
- Docker + docker compose v2 installed
- `.env.prod` created from `.env.prod.example` with real secrets (no `CHANGE_ME`)
- `etc/tls/fullchain.pem` and `etc/tls/privkey.pem` present (>= 30 days validity)
- `.db_password` file present (Docker secret for DB_PASSWORD)
- `ADMIN_ATTESTATION_KEY` set (human sign-off attestation)

## 1. Preflight environment validation
```bash
python scripts/preflight_env.py .env.prod
```
Must exit 0 before proceeding.

## 2. TLS bundle verification
```bash
python scripts/verify_tls_bundle.py etc/tls/fullchain.pem etc/tls/privkey.pem
```
Must exit 0 (cert + key match, expiry >= 30 days).

## 3. Compose config validation (dry-run)
```bash
docker compose config --quiet
```
Exit 0 = valid YAML/structure. No containers started.

## 4. Multi-stage build (no cache)
```bash
docker compose build --no-cache
```
Verify zero missing system deps / build failures.

## 5. Nginx config syntax
```bash
docker run --rm -v $(pwd)/nginx:/etc/nginx/conf.d:ro nginx:alpine nginx -t
```
Or on the host directly if nginx is installed: `nginx -t -c /path/to/default.conf`.

## 6. Start stack
```bash
docker compose up -d
```
Wait for `api`, `web`, `db`, `worker`, `ingress` healthchecks to become `healthy`.

## 7. Production smoke test
```bash
bash scripts/smoke_prod.sh
```
Covers: upload, SHA-256 verify, QR 308 redirect, download headers, paper-request SLA creation.

## 8. Attestation lock
Before publishing any release containing `DRAFT - REQUIRES HUMAN SIGN-OFF` text:
- Provide `ADMIN_ATTESTATION_KEY` to the API
- Confirm `packages/gap/src/attestation.py` `require_attested()` returns allowed

## 9. Backup + restore drill (dry-run)
```bash
ENCRYPTION_KEY=<key> DATABASE_URL=<url> R2_ENDPOINT=<endpoint> WEBHOOK_SECRET=<secret> \
  DB_PATH=./data/vault.db MANIFEST_DIR=./manifests BACKUP_DIR=./backups \
  bash scripts/backup_db.sh --check-only
```
Then run a full backup + isolated restore verification.

## 10. Scheduled backups (cron)
Add to root crontab (`crontab -e`):
```
# Daily encrypted off-site DB + manifest backup at 02:00 UTC
0 2 * * * /path/to/machinery-vault/scripts/backup_db.sh >> /var/log/machinery-vault/backup.log 2>&1
```

Or systemd timer (`/etc/systemd/system/machinery-vault-backup.timer`):
```
[Unit]
Description=machinery-vault daily encrypted backup

[Timer]
OnCalendar=*-*-* 02:00:00 UTC
Persistent=true

[Install]
WantedBy=timers.target
```

And service (`/etc/systemd/system/machinery-vault-backup.service`):
```
[Unit]
Description=machinery-vault backup job

[Service]
Type=oneshot
WorkingDirectory=/path/to/machinery-vault
EnvironmentFile=/path/to/machinery-vault/.env.prod
ExecStart=/path/to/machinery-vault/scripts/backup_db.sh
```

## 10. R2 Object Lock WORM verification
```bash
python scripts/verify_r2_worm_config.py
```
Confirms Object Lock enabled, COMPLIANCE/GOVERNANCE mode, 10-year retention.

## 11. Alert webhook dry-run
```bash
OVERDUE_ALERT_WEBHOOK=https://hooks.example.com/alert \
  python scripts/test_alert_webhook.py
```

## Rollback
```bash
docker compose down
git checkout v1.0.0-rc2   # or previous known-good tag
docker compose up -d
```
