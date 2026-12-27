import sys, os, tempfile, sqlite3
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import repository

def test_migrate_seed():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = repository.connect(path)
    repository.migrate(conn)
    repository.seed(conn)
    rows = conn.execute("SELECT COUNT(*) FROM manual_releases").fetchone()[0]
    assert rows >= 9
    conn.close()
    os.remove(path)

def test_append_only():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = repository.connect(path)
    repository.migrate(conn)
    repository.seed(conn)
    try:
        conn.execute("UPDATE manual_releases SET release_version='x' WHERE id=1")
        assert False, "update should fail"
    except sqlite3.Error:
        pass
    conn.close()
    os.remove(path)

def test_idempotency():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = repository.connect(path)
    repository.migrate(conn)
    # duplicate idempotency key rejected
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
