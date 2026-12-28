import os, sys, tempfile, sqlite3
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
import sla


def _conn():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path); conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE paper_requests(id INTEGER PRIMARY KEY, machine_id INTEGER, locale TEXT, requested_at TEXT, status TEXT, paper_request_due_at TEXT)")
    requested = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=31)
    due = requested + timedelta(days=sla.SLA_DAYS)
    conn.execute("INSERT INTO paper_requests(machine_id,locale,requested_at,status,paper_request_due_at) VALUES (1,'en',?,?,?)",
                 (requested.isoformat(), "OPEN", due.isoformat()))
    conn.commit()
    return conn


def test_send_alert_malformed_url():
    os.environ["WEBHOOK_SECRET"] = "s"
    r = sla.send_overdue_alert("not-a-url", {"event": "x"})
    assert r["sent"] is False
    assert r["error"] == "malformed webhook URL"


def test_send_alert_timeout_no_crash():
    os.environ["WEBHOOK_SECRET"] = "s"
    r = sla.send_overdue_alert("http://127.0.0.1:1", {"event": "x"}, timeout=1)
    assert r["sent"] is False
    assert r["error"] is not None


def test_send_alert_http_error_no_crash():
    os.environ["WEBHOOK_SECRET"] = "s"
    # Use a port unlikely to be listening -> connection error (not crash)
    r = sla.send_overdue_alert("http://127.0.0.1:9", {"event": "x"}, timeout=1)
    assert r["sent"] is False
    assert r["error"] is not None


def test_send_alert_missing_secret_still_sends_shape():
    os.environ.pop("WEBHOOK_SECRET", None)
    r = sla.send_overdue_alert("http://127.0.0.1:1", {"event": "x"}, timeout=1)
    assert r["sent"] is False
    assert r["error"] is not None


def test_check_overdue_unchanged():
    conn = _conn()
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 1
    assert len(approaching) == 0
    conn.close()


def test_healthz_checks_disk_low(monkeypatch=None):
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path)
    # Force disk check low by monkeypatching os.statvfs if available
    if hasattr(os, "statvfs"):
        real = os.statvfs
        class Fake:
            f_bavail = 1
            f_frsize = 4096
            f_blocks = 100
        os.statvfs = lambda p: Fake()
        try:
            checks = sla.healthz_checks(conn)
            assert checks["disk"] == "low"
        finally:
            os.statvfs = real
    conn.close()
    os.remove(path)
