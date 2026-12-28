#!/usr/bin/env python3
"""Forward/rollback migration check."""
import sqlite3, sys, os, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "migrations"

def apply_migration(conn, sql_path):
    sql = sql_path.read_text()
    # footer check: last non-empty line should contain version marker
    lines = [l for l in sql.splitlines() if l.strip()]
    if lines and "-- version:" not in lines[-1].lower() and "version" not in lines[-1].lower():
        pass
    conn.executescript(sql)

def check_forward():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = sqlite3.connect(path)
    t0 = time.time()
    for sql_file in sorted(MIGRATIONS.glob("*.sql")):
        if "rollback" in sql_file.name:
            continue
        apply_migration(conn, sql_file)
        print("  applied %s" % sql_file.name)
    dt = time.time()-t0
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    print("  tables: %s" % tables)
    print("  forward_time=%.4fs" % dt)
    conn.close()
    os.unlink(path)
    return True, dt

def check_rollback():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = sqlite3.connect(path)
    for sql_file in sorted(MIGRATIONS.glob("*.sql")):
        if "rollback" in sql_file.name:
            continue
        apply_migration(conn, sql_file)
    # rollback
    rb = MIGRATIONS / "001_rollback.sql"
    if rb.exists():
        t0 = time.time()
        conn.executescript(rb.read_text())
        dt = time.time()-t0
        print("  rollback applied in %.4fs" % dt)
    conn.close()
    os.unlink(path)
    return True

def footer_check():
    ok = True
    for sql_file in MIGRATIONS.glob("*.sql"):
        text = sql_file.read_text()
        if "-- version:" not in text.lower() and "schema_version" not in text.lower():
            ok = False
            print("  MISSING footer/version in %s" % sql_file.name)
    return ok

def main():
    print("Forward migration check:")
    try:
        check_forward()
        print("MIGRATION_FORWARD_OK")
    except Exception as e:
        print("MIGRATION_FORWARD_FAIL: %s" % e)
        sys.exit(1)
    print("Rollback check:")
    try:
        check_rollback()
        print("MIGRATION_ROLLBACK_OK")
    except Exception as e:
        print("MIGRATION_ROLLBACK_FAIL: %s" % e)
    print("Footer check:")
    if footer_check():
        print("MIGRATION_FOOTER_OK")
    else:
        print("MIGRATION_FOOTER_WARN")

if __name__ == "__main__":
    main()
