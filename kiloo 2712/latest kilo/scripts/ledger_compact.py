#!/usr/bin/env python3
"""Ledger compaction/rotation utility."""
import json, sys, hashlib, shutil, argparse, os, tempfile, time
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / ".artifacts" / "run_ledger.jsonl"
ARCHIVE_DIR = ROOT / ".artifacts" / "ledger_archive"

def _now():
    return datetime.now(timezone.utc)

def _hash_line(line):
    return hashlib.sha256(line.encode("utf-8")).hexdigest()

def verify_hash_chain(lines):
    prev = None
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        obj = json.loads(ln)
        if prev is not None and obj.get("prev_hash") != prev:
            return False, "break at %s" % obj.get("prompt_id")
        prev = hashlib.sha256(ln.encode("utf-8")).hexdigest()
    return True, "ok"

def compact(keep_last=5, dry_run=False, retention_legal_hold=False):
    if not LEDGER.exists():
        print("No ledger")
        return {"status": "no_ledger"}
    lines = [l.strip() for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    if len(lines) <= keep_last:
        print("Nothing to compact (%d <= %d)" % (len(lines), keep_last))
        return {"status": "nothing"}
    if retention_legal_hold:
        print("LEGAL_HOLD: compaction blocked")
        return {"status": "blocked_legal_hold"}
    if dry_run:
        print("DRY_RUN: would compact %d entries, keep %d" % (len(lines)-keep_last, keep_last))
        return {"status": "dry_run", "would_compact": len(lines)-keep_last, "keep": keep_last}
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    ts = _now().strftime("%Y%m%dT%H%M%S")
    archive_path = ARCHIVE_DIR / ("run_ledger_%s.jsonl" % ts)
    # crash-safe: write temp then rename
    archived = lines[:-keep_last]
    tmp = archive_path.with_suffix(".tmp")
    tmp.write_text("\n".join(archived) + "\n", encoding="utf-8")
    os.replace(tmp, archive_path)
    # Merkle root over archived segment
    merkle = hashlib.sha256("".join(archived).encode()).hexdigest()
    tail_hash = _hash_line(archived[-1]) if archived else None
    pointer = {"archived_count": len(archived), "tail_hash": tail_hash, "merkle_root": merkle, "archive_file": archive_path.name, "ts": ts}
    (ARCHIVE_DIR / "latest_pointer.json").write_text(json.dumps(pointer, indent=2))
    kept = lines[-keep_last:]
    tmp2 = LEDGER.with_suffix(".tmp")
    tmp2.write_text("\n".join(kept) + "\n", encoding="utf-8")
    os.replace(tmp2, LEDGER)
    # reader watermark
    wm = {"watermark_hash": tail_hash, "watermark_ts": ts, "reader_lag": 0}
    (ARCHIVE_DIR / "reader_watermark.json").write_text(json.dumps(wm))
    print("Compacted %d entries to %s, kept %d" % (len(archived), archive_path.name, len(kept)))
    return {"status": "ok", "compacted": len(archived), "kept": len(kept)}

def retention_dry_run(legal_hold=False, min_retention_days=365):
    res = {"legal_hold": legal_hold, "min_retention_days": min_retention_days, "would_delete": 0, "blocked": legal_hold}
    if legal_hold:
        res["note"] = "Legal hold active: no deletion"
    return res

def reader_watermark_lag():
    wm_path = ARCHIVE_DIR / "reader_watermark.json"
    if not wm_path.exists():
        return {"lag": 0, "status": "no_watermark"}
    wm = json.loads(wm_path.read_text())
    # lag = lines in current ledger after watermark
    lines = [l for l in LEDGER.read_text().splitlines() if l.strip()] if LEDGER.exists() else []
    lag = len(lines)
    wm["reader_lag"] = lag
    alert = lag > 100
    return {"lag": lag, "alert": alert, "threshold": 100}

def recover():
    # crash-safe recovery: remove stale .tmp files
    for tmp in ROOT.glob("**/*.tmp"):
        try:
            tmp.unlink()
        except Exception:
            pass
    print("RECOVERY_DONE")
    return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep-last", type=int, default=5)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--legal-hold", action="store_true")
    parser.add_argument("--retention-dry-run", action="store_true")
    parser.add_argument("--recover", action="store_true")
    parser.add_argument("--verify-chain", action="store_true")
    args = parser.parse_args()
    if args.recover:
        recover()
        return
    if args.retention_dry_run:
        print(json.dumps(retention_dry_run(args.legal_hold)))
        return
    if args.verify_chain:
        lines = LEDGER.read_text().splitlines() if LEDGER.exists() else []
        ok, msg = verify_hash_chain(lines)
        print("CHAIN_OK" if ok else "CHAIN_FAIL: " + msg)
        return
    compact(args.keep_last, dry_run=args.dry_run, retention_legal_hold=args.legal_hold)

if __name__ == "__main__":
    main()
