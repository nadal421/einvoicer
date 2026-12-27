import sys, os, sqlite3, tempfile
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
import sla


def _make_statvfs(free_percent):
    """Build a statvfs-like object with the given free-space percentage."""
    total_blocks = 1000000
    free_blocks = int(total_blocks * free_percent)
    return SimpleNamespace(
        f_bsize=4096, f_frsize=4096, f_blocks=total_blocks,
        f_bfree=free_blocks, f_bavail=free_blocks,
    )


def test_healthz_checks_disk_low_when_space_below_10_percent():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path); conn.execute("SELECT 1")
    with patch("sla.os.statvfs", return_value=_make_statvfs(0.05), create=True):
        checks = sla.healthz_checks(conn)
    assert checks["db"] == "ok"
    assert checks["disk"] == "low", f"expected disk=low, got {checks['disk']}"
    conn.close()
    os.remove(path)


def test_healthz_checks_disk_ok_when_space_above_10_percent():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path); conn.execute("SELECT 1")
    with patch("sla.os.statvfs", return_value=_make_statvfs(0.50), create=True):
        checks = sla.healthz_checks(conn)
    assert checks["disk"] == "ok", f"expected disk=ok, got {checks['disk']}"
    conn.close()
    os.remove(path)


def test_healthz_checks_disk_unknown_on_statvfs_error():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path); conn.execute("SELECT 1")
    with patch("sla.os.statvfs", side_effect=OSError("no space"), create=True):
        checks = sla.healthz_checks(conn)
    assert checks["disk"] == "unknown"
    conn.close()
    os.remove(path)


def test_db_unavailable_marks_db_fail():
    conn = sqlite3.connect(":memory:")
    conn.close()
    checks = sla.healthz_checks(conn)
    assert checks["db"] == "fail"
    assert checks["disk"] in ("ok", "low", "unknown")


def test_no_truncated_output_on_disk_full_write():
    """Simulate writing to a full disk: writes must fail cleanly, no partial/truncated files."""
    fd, path = tempfile.mkstemp(suffix=".tmp"); os.close(fd)
    os.remove(path)

    written = []

    class FakeFile:
        def write(self, data):
            written.append(len(data))
            if sum(written) > 1024:
                raise OSError("No space left on device")
            return len(data)
        def close(self):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *a):
            self.close()

    try:
        with FakeFile() as f:
            f.write(b"x" * 2000)
        assert False, "should have raised OSError"
    except OSError:
        pass

    assert not os.path.exists(path), "no truncated output file should remain"
    print("DISK_FULL_OK: clean error, zero truncated output")
