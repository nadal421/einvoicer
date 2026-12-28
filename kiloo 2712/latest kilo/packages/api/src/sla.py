import sqlite3, os, time, sys, importlib.util
from datetime import datetime, timedelta, timezone

# Load shared_py structured logging directly from file to avoid stdlib 'logging' collision
_logging_path = os.path.join(os.path.dirname(__file__), "..", "..", "shared_py", "src", "logging.py")
_spec = importlib.util.spec_from_file_location("vault_logging_s", _logging_path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
_slog = _mod.log

def _log(component, event, level="info", correlation_id=None, **fields):
    if _slog:
        _slog(component, event, level=level, correlation_id=correlation_id, **fields)

SLA_DAYS = int(os.environ.get("SLA_DAYS", "30"))

def _parse_due(due_str):
    """Parse due timestamp; normalize naive to UTC-aware."""
    dt = datetime.fromisoformat(due_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt

def check_overdue(conn):
    """Return list of paper requests past due, and those approaching day-25."""
    now = datetime.now(timezone.utc)
    overdue = []
    approaching = []
    rows = conn.execute("SELECT id, machine_id, locale, requested_at, status, paper_request_due_at FROM paper_requests WHERE status='OPEN'").fetchall()
    for r in rows:
        due = _parse_due(r["paper_request_due_at"])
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

def send_overdue_alert(webhook_url, payload, timeout=5):
    """Send a signed alert to OVERDUE_ALERT_WEBHOOK.

    Never raises: timeout, 5xx, malformed URL, connection errors are caught
    and returned as a failure record so the SLA worker never crashes.
    Returns dict: {sent: bool, status_code: int|None, error: str|None}
    """
    import json, hmac, hashlib
    import urllib.request
    import urllib.error
    from urllib.parse import urlparse

    result = {"sent": False, "status_code": None, "error": None}

    # Validate URL shape
    try:
        parsed = urlparse(webhook_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            result["error"] = "malformed webhook URL"
            return result
    except Exception as e:
        result["error"] = f"malformed webhook URL: {e}"
        return result

    secret = os.environ.get("WEBHOOK_SECRET", "")
    body = json.dumps(payload, sort_keys=True).encode()
    sig = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest() if secret else ""

    headers = {"Content-Type": "application/json"}
    if sig:
        headers["X-Webhook-Signature"] = "sha256=" + sig

    req = urllib.request.Request(webhook_url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            result["sent"] = True
            result["status_code"] = r.getcode()
    except urllib.error.HTTPError as e:
        result["error"] = f"HTTP {e.code}"
        result["status_code"] = e.code
    except Exception as e:
        result["error"] = type(e).__name__
    return result
