import sys, os, sqlite3, tempfile
from datetime import timezone, datetime, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
import sla


def _make_conn(due_offset_days):
    """Create a paper request due at `due_offset_days` from now."""
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path); conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE paper_requests(id INTEGER PRIMARY KEY, machine_id INTEGER, locale TEXT, requested_at TEXT, status TEXT, paper_request_due_at TEXT)")
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    # Add 1-second buffer so check_overdue's later utcnow() call doesn't
    # truncate boundary days (e.g. 6 days - epsilon -> .days == 5).
    due = now + timedelta(days=due_offset_days, seconds=1)
    requested = now - timedelta(days=30 - due_offset_days)
    conn.execute("INSERT INTO paper_requests(machine_id,locale,requested_at,status,paper_request_due_at) VALUES (1,'en',?,?,?)",
                 (requested.isoformat(), "OPEN", due.isoformat()))
    conn.commit()
    return conn


# ---- Step 50: SLA boundary transitions ----

def test_day_24_not_approaching():
    """Due in 6 days (day 24 of 30): not approaching (> 5 days remaining)."""
    conn = _make_conn(6)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 0
    conn.close()


def test_day_25_approaching():
    """Due in 5 days (day 25 of 30): approaching (<= 5 days remaining)."""
    conn = _make_conn(5)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 1
    conn.close()


def test_day_26_approaching():
    """Due in 4 days (day 26 of 30): approaching."""
    conn = _make_conn(4)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 1
    conn.close()


def test_day_29_approaching():
    """Due in 1 day (day 29 of 30): approaching."""
    conn = _make_conn(1)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 1
    conn.close()


def test_day_30_overdue():
    """Due now or earlier (day 30): overdue."""
    conn = _make_conn(0)
    conn.execute("UPDATE paper_requests SET paper_request_due_at = ?",
                 ((datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(seconds=1)).isoformat(),))
    conn.commit()
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 1
    assert len(approaching) == 0
    conn.close()


def test_day_31_overdue():
    """Due 1 day ago (day 31 of 30): overdue."""
    conn = _make_conn(-1)
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 1
    assert len(approaching) == 0
    conn.close()


def test_boundary_exactly_5_days():
    """Due in exactly 5 days: .days = 5 → approaching."""
    conn = _make_conn(5)
    overdue, approaching = sla.check_overdue(conn)
    assert len(approaching) == 1
    conn.close()


def test_boundary_exactly_6_days():
    """Due in exactly 6 days: .days = 6 → not approaching."""
    conn = _make_conn(6)
    overdue, approaching = sla.check_overdue(conn)
    assert len(approaching) == 0
    assert len(overdue) == 0
    conn.close()


def test_boundary_due_1_second_past():
    """Due 1 second ago: overdue."""
    conn = _make_conn(0)
    conn.execute("UPDATE paper_requests SET paper_request_due_at = ?",
                 ((datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(seconds=1)).isoformat(),))
    conn.commit()
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 1
    assert len(approaching) == 0
    conn.close()


def test_boundary_due_1_second_future():
    """Due 1 second in future: not overdue, approaching (days=0 <= 5)."""
    conn = _make_conn(0)
    conn.execute("UPDATE paper_requests SET paper_request_due_at = ?",
                 ((datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(seconds=1)).isoformat(),))
    conn.commit()
    overdue, approaching = sla.check_overdue(conn)
    assert len(overdue) == 0
    assert len(approaching) == 1
    conn.close()
