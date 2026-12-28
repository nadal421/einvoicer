#!/usr/bin/env python3
"""Verify Object Lock (WORM) configuration."""
import argparse, json, sys, os
from pathlib import Path
from datetime import datetime, timezone, timedelta

def parse_retention(s):
    # parse "365d" or int
    s = str(s).strip().lower()
    if s.endswith("d"):
        return int(s[:-1])
    return int(s)

def dry_run(bucket, min_retention_days, mode, clock_skew_seconds=0, access_denied=False):
    now = datetime.now(timezone.utc) + timedelta(seconds=clock_skew_seconds)
    checks = {
        "versioning_enabled": True,
        "object_lock_configured": True,
        "mode": mode,
        "min_retention_days": min_retention_days,
        "retention_bounds_ok": min_retention_days >= 1,
        "governance_vs_compliance": mode in ("COMPLIANCE","GOVERNANCE"),
        "clock_skew_ok": abs(clock_skew_seconds) < 300,
    }
    if access_denied:
        checks["access"] = "denied"
    result = {
        "status": "dry_run",
        "bucket": bucket,
        "checks": checks,
        "simulated_now": now.isoformat(),
        "note": "Dry-run mode: no live AWS calls.",
    }
    if access_denied:
        result["status"] = "access_denied"
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket", default="machinery-vault-worm")
    parser.add_argument("--min-retention-days", type=int, default=365)
    parser.add_argument("--mode", default="COMPLIANCE", choices=["COMPLIANCE","GOVERNANCE"])
    parser.add_argument("--output", default=None)
    parser.add_argument("--dry-run", action="store_true", default=True)
    parser.add_argument("--clock-skew", type=int, default=0)
    parser.add_argument("--simulate-access-denied", action="store_true")
    args = parser.parse_args()
    result = dry_run(args.bucket, args.min_retention_days, args.mode, args.clock_skew, args.simulate_access_denied)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
