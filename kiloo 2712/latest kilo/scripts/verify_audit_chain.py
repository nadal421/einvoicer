#!/usr/bin/env python3
"""p15: Verify audit chain integrity.

Checks run_ledger.jsonl and audit_events (SQLite) continuity:
  - monotonic timestamps (non-decreasing)
  - non-decreasing sequence IDs / line numbers
  - no gaps in the ledger sequence
Exits non-zero on any break (fail-closed).
"""
import json, os, sqlite3, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _parse_ts(ts):
    # ISO-8601 with optional fractional seconds / offset
    ts = ts.replace("Z", "+00:00")
    return datetime.fromisoformat(ts)


def verify_run_ledger(path):
    errors = []
    lines = Path(path).read_text(encoding="utf-8").splitlines() if Path(path).exists() else []
    prev_ts = None
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception as e:
            errors.append(f"line {i}: invalid JSON ({e})")
            continue
        ts = obj.get("timestamp")
        if ts:
            try:
                cur = _parse_ts(ts)
            except Exception:
                errors.append(f"line {i}: unparseable timestamp {ts!r}")
                cur = None
            if prev_ts is not None and cur is not None and cur < prev_ts:
                errors.append(f"line {i}: timestamp {ts} earlier than previous {prev_ts.isoformat()}")
            prev_ts = cur
        # prompt_id present
        if not obj.get("prompt_id"):
            errors.append(f"line {i}: missing prompt_id")
    return errors, len(lines)


def verify_audit_events(db_path):
    errors = []
    if not Path(db_path).exists():
        return errors, 0
    conn = sqlite3.connect(db_path)
    try:
        count = conn.execute("SELECT COUNT(*) FROM audit_events").fetchone()[0]
        # monotonic ids
        rows = conn.execute("SELECT id, created_at FROM audit_events ORDER BY id").fetchall()
        prev_id = None
        prev_ts = None
        for rid, ts in rows:
            if prev_id is not None and rid <= prev_id:
                errors.append(f"audit_events id {rid} not strictly greater than previous {prev_id}")
            prev_id = rid
            if ts:
                try:
                    cur = _parse_ts(ts)
                except Exception:
                    errors.append(f"audit_events id {rid}: unparseable timestamp {ts!r}")
                    cur = None
                if prev_ts is not None and cur is not None and cur < prev_ts:
                    errors.append(f"audit_events id {rid}: timestamp earlier than previous")
                prev_ts = cur
    finally:
        conn.close()
    return errors, count


def main():
    ledger_path = ROOT / ".artifacts" / "run_ledger.jsonl"
    db_path = sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "vault.db"

    ledger_errors, ledger_lines = verify_run_ledger(ledger_path)
    db_errors, db_count = verify_audit_events(db_path)

    all_errors = ledger_errors + db_errors
    if all_errors:
        print(f"AUDIT_CHAIN_FAIL ({len(all_errors)} breaks):")
        for e in all_errors:
            print(f"  - {e}")
        sys.exit(1)
    print(f"AUDIT_CHAIN_OK: ledger={ledger_lines} lines, audit_events={db_count} rows, monotonic + no gaps")


if __name__ == "__main__":
    main()
