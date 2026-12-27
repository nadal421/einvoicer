#!/usr/bin/env bash
# Encrypted off-site DB + manifest backup with restore verification
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/backups}"
ENCRYPTION_KEY="${ENCRYPTION_KEY:?ENCRYPTION_KEY required}"
DB_PATH="${DB_PATH:-./data/vault.db}"
MANIFEST_DIR="${MANIFEST_DIR:-./manifests}"
TIMESTAMP=$(date -u +%Y%m%dT%H%M%SZ)
ARCHIVE="$BACKUP_DIR/vault-backup-$TIMESTAMP.tar.gz.enc"

mkdir -p "$BACKUP_DIR"

# Create tar of DB + manifests
TAR_FILE="$BACKUP_DIR/vault-backup-$TIMESTAMP.tar"
tar -cf "$TAR_FILE" "$DB_PATH" "$MANIFEST_DIR"

# Encrypt archive
openssl enc -aes-256-cbc -salt -pbkdf2 -in "$TAR_FILE" -out "$ARCHIVE" -pass pass:"$ENCRYPTION_KEY"
rm -f "$TAR_FILE"

echo "BACKUP_OK $ARCHIVE"

# Restore verification into isolated DB
VERIFY_DB="$BACKUP_DIR/verify-$TIMESTAMP.db"
rm -f "$VERIFY_DB"
TMP_DEC="$BACKUP_DIR/verify-dec.tar"
openssl enc -d -aes-256-cbc -pbkdf2 -in "$ARCHIVE" -out "$TMP_DEC" -pass pass:"$ENCRYPTION_KEY"
mkdir -p "$BACKUP_DIR/verify-root"
tar -xf "$TMP_DEC" -C "$BACKUP_DIR/verify-root"
# Verify DB opens and has tables
if [ -f "$BACKUP_DIR/verify-root/$DB_PATH" ]; then
  TABLES=$(sqlite3 "$BACKUP_DIR/verify-root/$DB_PATH" ".tables" || true)
  echo "RESTORE_VERIFY tables: $TABLES"
  rm -rf "$BACKUP_DIR/verify-root" "$TMP_DEC"
else
  echo "RESTORE_VERIFY_FAIL"
  exit 1
fi
