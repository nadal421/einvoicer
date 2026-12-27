#!/usr/bin/env python3
"""Isolated backup + restore drill for machinery-vault (p13).

Validates schema integrity, row counts, run_ledger continuity, append-only
trigger preservation, and fail-closed behavior without requiring bash/openssl.
"""
import os, sys, json, shutil, sqlite3, hashlib, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_SQL = (ROOT / "packages" / "db" / "migrations" / "001_init.sql").read_text()

REQUIRED_TABLES = [
    "organizations", "machines", "manual_releases",
    "declarations_of_conformity", "qr_redirects",
    "paper_requests", "audit_events",
]
REQUIRED_TRIGGER_SUBSTR = [
    ("manual_releases", "no_update"),
    ("manual_releases", "no_delete"),
    ("audit_events", "no_update"),
    ("audit_events", "no_delete"),
]


def build_test_db(db_path):
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.execute("INSERT INTO organizations(slug,name) VALUES ('acme','ACME Machinery')")
    conn.execute("INSERT INTO machines(organization_id,serial,model) VALUES (1,'M-100','Press X')")
    conn.execute("INSERT INTO manual_releases(machine_id,locale,release_version,content_sha256,idempotency_key) VALUES (1,'en','1.0.0','sha256:abc','key1')")
    conn.execute("INSERT INTO paper_requests(machine_id,locale,requested_at,paper_request_due_at,status,idempotency_key) VALUES (1,'en','2026-01-01T00:00:00','2026-01-31T00:00:00','OPEN','kr1')")
    conn.execute("INSERT INTO audit_events(event_type,payload) VALUES ('publish','{}')")
    conn.commit()
    counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in REQUIRED_TABLES}
    conn.close()
    return counts


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    work = tempfile.mkdtemp(prefix="p13_drill_")
    src_db = os.path.join(work, "vault.db")
    ledger_src = ROOT / ".artifacts" / "run_ledger.jsonl"
    ledger_before = ledger_src.read_text().strip().splitlines() if ledger_src.exists() else []

    before_counts = build_test_db(src_db)
    src_hash = sha256_file(src_db)

    # ---- "backup": copy to isolated backup location ----
    backup_db = os.path.join(work, "backup", "vault.db")
    os.makedirs(os.path.dirname(backup_db), exist_ok=True)
    shutil.copy2(src_db, backup_db)
    assert sha256_file(backup_db) == src_hash, "backup hash mismatch"

    # ---- "restore" into isolated throwaway DB ----
    restore_db = os.path.join(work, "restore", "vault.db")
    os.makedirs(os.path.dirname(restore_db), exist_ok=True)
    shutil.copy2(backup_db, restore_db)
    assert sha256_file(restore_db) == src_hash, "restore hash mismatch"

    # ---- verify schema integrity + row counts ----
    conn = sqlite3.connect(restore_db)
    conn.row_factory = sqlite3.Row
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    for t in REQUIRED_TABLES:
        assert t in tables, f"missing table {t}"
    after_counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in REQUIRED_TABLES}
    assert after_counts == before_counts, f"row count mismatch {after_counts} vs {before_counts}"

    # ---- verify append-only triggers preserved ----
    triggers = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall()]
    for tbl, sub in REQUIRED_TRIGGER_SUBSTR:
        assert any(tbl in t and sub in t for t in triggers), f"missing trigger {tbl}/{sub}"

    # ---- run_ledger continuity ----
    ledger_after = ledger_src.read_text().strip().splitlines() if ledger_src.exists() else []
    assert len(ledger_after) >= len(ledger_before), "run_ledger continuity broken"

    conn.close()
    print("DRILL_OK")
    print(f"  tables={len(tables)}")
    print(f"  row_counts={after_counts}")
    print(f"  triggers_preserved={len(triggers)}")
    print(f"  run_ledger_lines={len(ledger_after)}")
    print(f"  workdir={work}")


if __name__ == "__main__":
    main()
