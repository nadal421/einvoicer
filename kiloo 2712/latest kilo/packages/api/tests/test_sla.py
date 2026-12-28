import sys, os, sqlite3, tempfile
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import sla

def _conn_with_request(days_ago, status="OPEN"):
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path); conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE paper_requests(id INTEGER PRIMARY KEY, machine_id INTEGER, locale TEXT, requested_at TEXT, status TEXT, paper_request_due_at TEXT)")
    requested = (datetime.now(timezone.utc) - timedelta(days=days_ago)).replace(tzinfo=None)
    due = requested + timedelta(days=sla.SLA_DAYS)
    conn.execute("INSERT INTO paper_requests(machine_id,locale,requested_at,status,paper_request_due_at) VALUES (1,'en',?,?,?)",
                 (requested.isoformat(), status, due.isoformat()))
    conn.commit()
    return conn

def test_overdue_past_due():
    conn = _conn_with_request(days_ago=31)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 1
    assert len(approaching) == 0

def test_not_overdue_future():
    conn = _conn_with_request(days_ago=1)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0

def test_day_25_approaching_boundary():
    conn = _conn_with_request(days_ago=25)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 1

def test_day_26_still_approaching():
    # 26 days ago -> due in 4 days -> still within 5-day alert window
    conn = _conn_with_request(days_ago=26)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 1

def test_day_20_not_approaching():
    conn = _conn_with_request(days_ago=20)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 0

def test_healthz_checks_db_ok():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path); conn.execute("SELECT 1")
    checks = sla.healthz_checks(conn)
    assert checks["db"] == "ok"
    conn.close()
    os.remove(path)
