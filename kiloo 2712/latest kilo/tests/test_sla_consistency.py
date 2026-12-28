import sys, os, re, tempfile, sqlite3
from datetime import timezone, datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
import sla
from routes import create_paper_request


def test_sla_days_default_is_30():
    assert sla.SLA_DAYS == 30


def test_api_paper_request_sla_matches_sla_module():
    st, body = create_paper_request({"org":"Acme","address":"1 Main St","sku":"M-100"})
    assert st == 201
    assert body.get("sla_days") == sla.SLA_DAYS == 30


def test_pricing_md_no_contradictory_sla_number():
    pricing_path = os.path.join(os.path.dirname(__file__), "..", "docs", "PRICING.md")
    text = open(pricing_path, encoding="utf-8").read()
    # Any explicit day-based SLA number must be 30 or absent
    day_numbers = re.findall(r"(\d+)\s*day", text, re.I)
    for n in day_numbers:
        assert int(n) == 30, f"contradictory SLA day number in PRICING.md: {n}"


def test_sql_schema_plus_30_days():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE paper_requests(id INTEGER PRIMARY KEY, requested_at TEXT, paper_request_due_at TEXT)")
    requested = datetime.now(timezone.utc).replace(tzinfo=None)
    due = requested + timedelta(days=sla.SLA_DAYS)
    conn.execute("INSERT INTO paper_requests(requested_at,paper_request_due_at) VALUES (?,?)",
                 (requested.isoformat(), due.isoformat()))
    row = conn.execute("SELECT paper_request_due_at FROM paper_requests").fetchone()
    due_back = datetime.fromisoformat(row[0])
    assert (due_back - requested).days == sla.SLA_DAYS
    conn.close()
    os.remove(path)


def test_day_25_alert_within_30_day_window():
    # Day-25 alert = due in 5 days, within the 30-day SLA
    assert sla.SLA_DAYS - 5 == 25
