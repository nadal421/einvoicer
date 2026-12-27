import sys, os, sqlite3, tempfile
from unittest.mock import patch
from types import SimpleNamespace
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
from routes import readyz, healthz


# ---- Step 51: /readyz non-200 failure conditions ----

def test_readyz_ok_defaults():
    """Default readyz() with no db_path, no env check → 200."""
    st, body = readyz()
    assert st == 200
    assert body["status"] == "ready"


def test_readyz_db_unavailable():
    """readyz with nonexistent DB path → 503."""
    st, body = readyz(db_path="/nonexistent/path/to/db.sqlite")
    assert st == 503
    assert body["status"] == "not ready"
    assert body["checks"]["db"] == "fail"


def test_readyz_db_available():
    """readyz with valid DB → db=ok."""
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path)
    conn.execute("SELECT 1")
    conn.close()
    st, body = readyz(db_path=path)
    assert st == 200
    assert body["checks"]["db"] == "ok"
    os.remove(path)


def test_readyz_env_missing():
    """readyz(check_env=True) without required env vars → 503."""
    saved = {v: os.environ.get(v) for v in ("DATABASE_URL", "R2_ENDPOINT", "WEBHOOK_SECRET", "ENCRYPTION_KEY")}
    for v in saved:
        if saved[v] is not None:
            del os.environ[v]
    try:
        st, body = readyz(check_env=True)
        assert st == 503
        assert body["checks"]["env"] == "missing"
    finally:
        for v, val in saved.items():
            if val is not None:
                os.environ[v] = val


def test_readyz_env_present():
    """readyz(check_env=True) with all required env vars → env=ok."""
    saved = {}
    for v in ("DATABASE_URL", "R2_ENDPOINT", "WEBHOOK_SECRET", "ENCRYPTION_KEY"):
        saved[v] = os.environ.get(v)
        os.environ[v] = "test-value"
    try:
        st, body = readyz(check_env=True)
        assert st == 200
        assert body["checks"]["env"] == "ok"
    finally:
        for v, val in saved.items():
            if val is None:
                os.environ.pop(v, None)
            else:
                os.environ[v] = val


def test_readyz_disk_low_mocked():
    """Disk below 10% threshold → 503 with disk=low."""
    total = 1000000
    free = int(total * 0.05)  # 5% free
    fake = SimpleNamespace(f_bsize=4096, f_frsize=4096, f_blocks=total // 4096,
                           f_bfree=free // 4096, f_bavail=free // 4096)

    with patch("routes.os.statvfs", return_value=fake, create=True):
        st, body = readyz()
        assert st == 503
        assert body["checks"]["disk"] == "low"
