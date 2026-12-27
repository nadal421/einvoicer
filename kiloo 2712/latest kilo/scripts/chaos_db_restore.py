#!/usr/bin/env python3
"""p16 step 45: Chaos DB restore testing.

Runs restore-drill verification against:
1. A deliberately corrupted backup (bit-flipped bytes)
2. A truncated backup file
3. A backup missing the append-only trigger schema

Each must be fail-closed: verification rejects with a clear error, no silent pass.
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


def build_healthy_db(db_path):
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.execute("INSERT INTO organizations(slug,name) VALUES ('acme','ACME Machinery')")
    conn.execute("INSERT INTO machines(organization_id,serial,model) VALUES (1,'M-100','Press X')")
    conn.execute("INSERT INTO manual_releases(machine_id,locale,release_version,content_sha256,idempotency_key) VALUES (1,'en','1.0.0','sha256:abc','key1')")
    conn.execute("INSERT INTO paper_requests(machine_id,locale,requested_at,paper_request_due_at,status,idempotency_key) VALUES (1,'en','2026-01-01T00:00:00','2026-01-31T00:00:00','OPEN','kr1')")
    conn.execute("INSERT INTO audit_events(event_type,payload) VALUES ('publish','{}')")
    conn.commit()
    conn.close()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_restore(backup_path):
    """Simulate restore_drill verification on a backup file. Returns (ok, error_msg)."""
    tmp = tempfile.mkdtemp(prefix="chaos_verify_")
    try:
        restore_db = os.path.join(tmp, "restore.db")
        shutil.copy2(backup_path, restore_db)

        # Hash must match
        if sha256_file(restore_db) != sha256_file(backup_path):
            return False, "restore hash mismatch"

        conn = sqlite3.connect(restore_db)
        conn.row_factory = sqlite3.Row
        try:
            tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            for t in REQUIRED_TABLES:
                if t not in tables:
                    return False, f"missing table {t}"
            triggers = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall()]
            for tbl, sub in REQUIRED_TRIGGER_SUBSTR:
                if not any(tbl in t and sub in t for t in triggers):
                    return False, f"missing trigger {tbl}/{sub}"
            # Integrity check
            integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                return False, f"integrity check failed: {integrity}"
        except sqlite3.DatabaseError as e:
            return False, f"database error: {e}"
        finally:
            conn.close()
        return True, None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_chaos():
    work = tempfile.mkdtemp(prefix="chaos_db_")
    results = {}

    # ---- 1. Healthy baseline (should pass) ----
    healthy_db = os.path.join(work, "healthy.db")
    build_healthy_db(healthy_db)
    ok, err = verify_restore(healthy_db)
    results["healthy"] = (ok, err)
    assert ok, f"healthy backup should pass: {err}"

    # ---- 2. Corrupted backup (bit-flipped bytes in DB) ----
    corrupted_db = os.path.join(work, "corrupted.db")
    shutil.copy2(healthy_db, corrupted_db)
    with open(corrupted_db, "r+b") as f:
        f.seek(100)
        b = bytearray(f.read(16))
        for i in range(len(b)):
            b[i] ^= 0xFF
        f.seek(100)
        f.write(bytes(b))
    ok, err = verify_restore(corrupted_db)
    results["corrupted"] = (ok, err)
    assert not ok, f"corrupted backup should fail: {err}"
    assert "integrity" in err.lower() or "database" in err.lower() or "mismatch" in err.lower(), f"unexpected error: {err}"

    # ---- 3. Truncated file ----
    truncated_db = os.path.join(work, "truncated.db")
    with open(healthy_db, "rb") as f:
        data = f.read()
    with open(truncated_db, "wb") as f:
        f.write(data[: len(data) // 2])
    ok, err = verify_restore(truncated_db)
    results["truncated"] = (ok, err)
    assert not ok, f"truncated backup should fail: {err}"

    # ---- 4. Missing trigger schema ----
    no_trigger_db = os.path.join(work, "no_trigger.db")
    conn = sqlite3.connect(no_trigger_db)
    conn.executescript(SCHEMA_SQL)
    # Drop the triggers
    conn.execute("DROP TRIGGER IF EXISTS manual_releases_no_update")
    conn.execute("DROP TRIGGER IF EXISTS manual_releases_no_delete")
    conn.execute("DROP TRIGGER IF EXISTS audit_events_no_update")
    conn.execute("DROP TRIGGER IF EXISTS audit_events_no_delete")
    conn.commit()
    conn.close()
    ok, err = verify_restore(no_trigger_db)
    results["missing_triggers"] = (ok, err)
    assert not ok, f"missing-trigger backup should fail: {err}"
    assert "trigger" in err.lower(), f"unexpected error: {err}"

    shutil.rmtree(work, ignore_errors=True)

    print("CHAOS_DB_OK:")
    for name, (ok, err) in results.items():
        print(f"  {name}: {'PASS' if ok else 'FAIL-REJECTED'} {err or ''}")
    return results


if __name__ == "__main__":
    run_chaos()
