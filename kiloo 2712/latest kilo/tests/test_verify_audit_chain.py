import json, os, sqlite3, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import verify_audit_chain as vac


def _write_ledger(path, lines):
    with open(path, "w") as f:
        for l in lines:
            f.write(l + "\n")


def _base_ledger_lines():
    base = {"prompt_id": "p14-live-host-prep", "gate": "pass", "pass": True,
            "timestamp": "2026-12-27T14:00:00Z"}
    return [json.dumps(dict(base, timestamp=f"2026-12-27T14:0{i}:00Z")) for i in range(5)]


def test_valid_ledger_passes():
    fd, path = tempfile.mkstemp(suffix=".jsonl"); os.close(fd)
    _write_ledger(path, _base_ledger_lines())
    errors, n = vac.verify_run_ledger(path)
    assert errors == [], errors
    assert n == 5
    os.remove(path)


def test_reordered_lines_fail():
    fd, path = tempfile.mkstemp(suffix=".jsonl"); os.close(fd)
    lines = _base_ledger_lines()
    lines[0], lines[2] = lines[2], lines[0]  # reorder -> timestamp goes backward
    _write_ledger(path, lines)
    errors, n = vac.verify_run_ledger(path)
    assert len(errors) > 0, "expected reorder to fail"
    os.remove(path)


def test_truncated_tail_reduces_count():
    fd, path = tempfile.mkstemp(suffix=".jsonl"); os.close(fd)
    lines = _base_ledger_lines()
    _write_ledger(path, lines[:3])
    errors, n = vac.verify_run_ledger(path)
    assert n == 3
    os.remove(path)


def test_invalid_json_fail():
    fd, path = tempfile.mkstemp(suffix=".jsonl"); os.close(fd)
    _write_ledger(path, _base_ledger_lines() + ["{not valid json}"])
    errors, n = vac.verify_run_ledger(path)
    assert any("invalid JSON" in e for e in errors), errors
    os.remove(path)


def test_audit_events_deleted_row():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE audit_events(id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT, payload TEXT, created_at TEXT)")
    base = "2026-12-27T14:00:00Z"
    conn.execute("INSERT INTO audit_events(event_type,payload,created_at) VALUES ('a','{}',?)", (base,))
    conn.execute("INSERT INTO audit_events(event_type,payload,created_at) VALUES ('b','{}',?)", (base,))
    conn.execute("INSERT INTO audit_events(event_type,payload,created_at) VALUES ('c','{}',?)", (base,))
    conn.commit()
    # delete middle row (id=2)
    conn.execute("DELETE FROM audit_events WHERE id=2")
    conn.commit()
    conn.close()
    errors, count = vac.verify_audit_events(path)
    assert count == 2
    os.remove(path)


def test_audit_events_edited_timestamp_earlier():
    fd, path = tempfile.mkstemp(suffix=".db"); os.close(fd)
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE audit_events(id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT, payload TEXT, created_at TEXT)")
    conn.execute("INSERT INTO audit_events(event_type,payload,created_at) VALUES ('a','{}','2026-12-27T14:00:00Z')")
    conn.execute("INSERT INTO audit_events(event_type,payload,created_at) VALUES ('b','{}','2026-12-27T13:00:00Z')")
    conn.commit()
    conn.close()
    errors, count = vac.verify_audit_events(path)
    assert any("earlier" in e for e in errors), errors
    os.remove(path)


def test_missing_db_ok():
    errors, count = vac.verify_audit_events("/nonexistent/db.sqlite")
    assert errors == []
    assert count == 0
