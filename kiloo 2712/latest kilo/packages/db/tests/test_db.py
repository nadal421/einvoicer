import sys, os, tempfile, sqlite3
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import repository

REQUIRED_TRIGGERS = [
    "manual_releases_no_update",
    "manual_releases_no_delete",
    "audit_events_no_update",
    "audit_events_no_delete",
]


def _migrated_conn():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = repository.connect(path)
    repository.migrate(conn)
    repository.seed(conn)
    return conn, path


def test_migrate_seed():
    conn, path = _migrated_conn()
    rows = conn.execute("SELECT COUNT(*) FROM manual_releases").fetchone()[0]
    assert rows >= 9
    conn.close()
    os.remove(path)


def test_manual_releases_append_only():
    conn, path = _migrated_conn()
    for stmt in ["UPDATE manual_releases SET release_version='x' WHERE id=1",
                 "DELETE FROM manual_releases WHERE id=1"]:
        try:
            conn.execute(stmt)
            assert False, f"should have raised: {stmt}"
        except sqlite3.Error:
            pass
    conn.close()
    os.remove(path)


def test_audit_events_append_only():
    conn, path = _migrated_conn()
    conn.execute("INSERT INTO audit_events(event_type,payload) VALUES (?,?)", ("test","{}"))
    eid = conn.execute("SELECT id FROM audit_events").fetchone()[0]
    for stmt in [f"UPDATE audit_events SET payload='x' WHERE id={eid}",
                 f"DELETE FROM audit_events WHERE id={eid}"]:
        try:
            conn.execute(stmt)
            assert False, f"should have raised: {stmt}"
        except sqlite3.Error:
            pass
    conn.close()
    os.remove(path)


def test_triggers_present_after_migration():
    conn, path = _migrated_conn()
    names = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='trigger'"
    ).fetchall()]
    for t in REQUIRED_TRIGGERS:
        assert t in names, f"missing trigger {t}"
    conn.close()
    os.remove(path)


def test_triggers_survive_remigration():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = repository.connect(path)
    repository.migrate(conn)
    # Re-run migration (idempotent via IF NOT EXISTS)
    repository.migrate(conn)
    names = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='trigger'"
    ).fetchall()]
    for t in REQUIRED_TRIGGERS:
        assert t in names, f"missing trigger after remigration {t}"
    conn.close()
    os.remove(path)


def test_idempotency():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = repository.connect(path)
    repository.migrate(conn)
    conn.execute("INSERT INTO organizations(slug,name) VALUES ('o','O')")
    oid = conn.execute("SELECT id FROM organizations WHERE slug='o'").fetchone()[0]
    conn.execute("INSERT INTO machines(organization_id,serial,model) VALUES (?,?,?)", (oid,"S","M"))
    mid = conn.execute("SELECT id FROM machines WHERE serial='S'").fetchone()[0]
    conn.execute("INSERT INTO manual_releases(machine_id,locale,release_version,content_sha256,idempotency_key) VALUES (?,?,?,?,?)", (mid,"en","1","abc","key1"))
    try:
        conn.execute("INSERT INTO manual_releases(machine_id,locale,release_version,content_sha256,idempotency_key) VALUES (?,?,?,?,?)", (mid,"en","2","def","key1"))
        assert False
    except sqlite3.IntegrityError:
        pass
    conn.close()
    os.remove(path)
