#!/usr/bin/env python3
"""Schema validator and integrity checker for run_ledger.jsonl."""
import json, sys, hashlib, math
from datetime import datetime
from pathlib import Path

REQUIRED_FIELDS = {"prompt_id", "timestamp"}

def _parse_ts(ts):
    ts = ts.replace("Z", "+00:00")
    return datetime.fromisoformat(ts)

def _check_canonical(raw, obj):
    errs = []
    try:
        raw.encode("utf-8").decode("utf-8")
    except Exception:
        errs.append("non-UTF8")
    if "NaN" in raw or "Infinity" in raw:
        errs.append("NaN/Infinity present")
    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, float):
            import math as _m
            if not _m.isfinite(o):
                errs.append("non-finite float")
    try:
        walk(obj)
    except Exception as e:
        errs.append(f"walk error {e}")
    return errs

def validate(ledger_path, check_hash_chain=False, monotonic_seq=True, reject_dup_event_id=True):
    errors = []
    poison = []
    p = Path(ledger_path)
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    prev_ts = None
    prev_hash = None
    seen_prompts = set()
    seen_event_ids = set()
    seq = 0
    count = 0
    for i, raw in enumerate(lines, 1):
        raw_stripped = raw.strip()
        if not raw_stripped:
            continue
        count += 1
        try:
            obj = json.loads(raw_stripped)
        except json.JSONDecodeError as e:
            poison.append("line %d: invalid JSON (%s)" % (i, e))
            continue
        canon_errs = _check_canonical(raw_stripped, obj)
        for ce in canon_errs:
            errors.append("line %d: canonicalization %s" % (i, ce))
        missing = REQUIRED_FIELDS - set(obj.keys())
        if missing:
            errors.append("line %d: missing fields %s" % (i, sorted(missing)))
        pid = obj.get("prompt_id")
        if pid and pid in seen_prompts:
            errors.append("line %d: duplicate prompt_id %r" % (i, pid))
        if pid:
            seen_prompts.add(pid)
        eid = obj.get("event_id")
        if reject_dup_event_id and eid:
            if eid in seen_event_ids:
                errors.append("line %d: duplicate event_id %r" % (i, eid))
            seen_event_ids.add(eid)
        if "pass" not in obj and "gate" not in obj:
            errors.append("line %d: missing 'pass' or 'gate' field" % i)
        if monotonic_seq and "seq" in obj:
            if obj["seq"] <= seq:
                errors.append("line %d: non-monotonic seq %s" % (i, obj["seq"]))
            seq = max(seq, obj["seq"])
        ts = obj.get("timestamp")
        if ts:
            try:
                cur = _parse_ts(ts)
            except Exception:
                errors.append("line %d: unparseable timestamp %r" % (i, ts))
                cur = None
            if prev_ts is not None and cur is not None and cur < prev_ts:
                errors.append("line %d: timestamp %s earlier than previous" % (i, ts))
            prev_ts = cur
        if check_hash_chain:
            line_hash = hashlib.sha256(raw_stripped.encode()).hexdigest()
            if prev_hash is not None and obj.get("prev_hash") != prev_hash:
                errors.append("line %d: hash chain break (prev_hash mismatch)" % i)
            prev_hash = line_hash
    for p in poison:
        errors.append("POISON_QUARANTINED: " + p)
    return errors, count

def main():
    ledger_path = sys.argv[1] if len(sys.argv) > 1 else ".artifacts/run_ledger.jsonl"
    hash_chain = "--hash-chain" in sys.argv
    errors, count = validate(ledger_path, check_hash_chain=hash_chain)
    if errors:
        print("LEDGER_INVALID (%d issues):" % len(errors))
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    print("LEDGER_VALID: %d entries, monotonic, schema OK" % count + (" (hash-chain checked)" if hash_chain else ""))

if __name__ == "__main__":
    main()
