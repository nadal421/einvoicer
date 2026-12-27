import sqlite3, os, time
from datetime import datetime, timedelta

SLA_DAYS = int(os.environ.get("SLA_DAYS", "30"))

def check_overdue(conn):
    """Return list of paper requests past due, and those approaching day-25."""
    now = datetime.utcnow()
    overdue = []
    approaching = []
    rows = conn.execute("SELECT id, machine_id, locale, requested_at, status, paper_request_due_at FROM paper_requests WHERE status='OPEN'").fetchall()
    for r in rows:
        due = datetime.fromisoformat(r["paper_request_due_at"])
        if due < now:
            overdue.append(dict(r))
        elif (due - now).days <= 5:
            approaching.append(dict(r))
    return overdue, approaching

def healthz_checks(conn):
    checks = {"db": "ok", "disk": "ok"}
    try:
        conn.execute("SELECT 1").fetchone()
    except Exception:
        checks["db"] = "fail"
    # disk usage
    try:
        st = os.statvfs(".")
        free = st.f_bavail * st.f_frsize
        total = st.f_blocks * st.f_frsize
        if total and free / total < 0.10:
            checks["disk"] = "low"
    except Exception:
        checks["disk"] = "unknown"
    return checks
