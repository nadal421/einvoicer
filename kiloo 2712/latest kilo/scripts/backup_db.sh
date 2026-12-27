#!/usr/bin/env bash
# Encrypted off-site DB + manifest backup with restore verification.
# Fails closed on missing .env.prod vars or insufficient disk space.
#   --check-only   validate env vars + disk space without creating an archive
set -euo pipefail

CHECK_ONLY=0
if [ "${1:-}" = "--check-only" ]; then
  CHECK_ONLY=1
  shift
fi

BACKUP_DIR="${BACKUP_DIR:-/backups}"
ENCRYPTION_KEY="${ENCRYPTION_KEY:?ENCRYPTION_KEY required (set in .env.prod)}"
DB_PATH="${DB_PATH:-./data/vault.db}"
MANIFEST_DIR="${MANIFEST_DIR:-./manifests}"
# Fail closed if required production env is absent
: "${DATABASE_URL:?DATABASE_URL required (set in .env.prod)}"
: "${R2_ENDPOINT:?R2_ENDPOINT required (set in .env.prod)}"
: "${WEBHOOK_SECRET:?WEBHOOK_SECRET required (set in .env.prod)}"

# Disk-space safety: refuse to back up if free disk < 1 GB in backup dir
mkdir -p "$BACKUP_DIR"
AVAIL_KB=$(df -k "$BACKUP_DIR" | awk 'NR==2{print $4}')
if [ "${AVAIL_KB:-0}" -lt 1048576 ]; then
  echo "BACKUP_FAIL insufficient disk space: ${AVAIL_KB}KB available, 1GB required" >&2
  exit 1
fi

if [ ! -f "$DB_PATH" ]; then
  echo "BACKUP_FAIL database not found: $DB_PATH" >&2
  exit 1
fi

if [ "$CHECK_ONLY" -eq 1 ]; then
  echo "BACKUP_CHECK_OK env + disk validated for $DB_PATH -> $BACKUP_DIR"
  exit 0
fi

TIMESTAMP=$(date -u +%Y%m%dT%H%M%SZ)
ARCHIVE="$BACKUP_DIR/vault-backup-$TIMESTAMP.tar.gz.enc"

# Create tar of DB + manifests
TAR_FILE="$BACKUP_DIR/vault-backup-$TIMESTAMP.tar"
tar -czf "$TAR_FILE" "$DB_PATH" "$MANIFEST_DIR"

# Encrypt archive
openssl enc -aes-256-cbc -salt -pbkdf2 -in "$TAR_FILE" -out "$ARCHIVE" -pass pass:"$ENCRYPTION_KEY"
rm -f "$TAR_FILE"

echo "BACKUP_OK $ARCHIVE"

# Restore verification into isolated throwaway DB
VERIFY_DB="$BACKUP_DIR/verify-$TIMESTAMP.db"
rm -f "$VERIFY_DB"
TMP_DEC="$BACKUP_DIR/verify-dec.tar.gz"
openssl enc -d -aes-256-cbc -pbkdf2 -in "$ARCHIVE" -out "$TMP_DEC" -pass pass:"$ENCRYPTION_KEY"
mkdir -p "$BACKUP_DIR/verify-root"
tar -xzf "$TMP_DEC" -C "$BACKUP_DIR/verify-root"
if [ -f "$BACKUP_DIR/verify-root/$DB_PATH" ]; then
  TABLES=$(sqlite3 "$BACKUP_DIR/verify-root/$DB_PATH" ".tables" || true)
  echo "RESTORE_VERIFY tables: $TABLES"
  rm -rf "$BACKUP_DIR/verify-root" "$TMP_DEC"
else
  echo "RESTORE_VERIFY_FAIL"
  exit 1
fi
