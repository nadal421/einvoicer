#!/usr/bin/env python3
"""p14: R2 Object Lock WORM configuration verification.

Checks Object Lock enabled, default retention mode (COMPLIANCE/GOVERNANCE),
and 10-year retention window. Supports --mock-mode reading a JSON payload
for offline CI (no AWS/boto3 or network required).
"""
import json
import os
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEN_YEARS_DAYS = 3650


def _fail(msg):
    print(f"R2_WORM_FAIL: {msg}")
    sys.exit(1)


def _check(payload):
    errors = []

    # Object Lock enabled
    lock = payload.get("ObjectLockEnabled")
    if lock != "Enabled":
        errors.append(f"ObjectLockEnabled expected 'Enabled', got {lock!r}")

    # Default retention mode
    rule = payload.get("DefaultRetention", {}) or {}
    mode = rule.get("Mode")
    if mode not in ("COMPLIANCE", "GOVERNANCE"):
        errors.append(f"DefaultRetention.Mode must be COMPLIANCE/GOVERNANCE, got {mode!r}")

    # 10-year retention window
    days = rule.get("Days")
    years = rule.get("Years")
    if days is not None and days < TEN_YEARS_DAYS:
        errors.append(f"DefaultRetention.Days {days} < 10 years ({TEN_YEARS_DAYS})")
    if years is not None and years < 10:
        errors.append(f"DefaultRetention.Years {years} < 10")
    if days is None and years is None:
        errors.append("DefaultRetention: neither Days nor Years set")

    if errors:
        for e in errors:
            print(f"  - {e}")
        _fail("R2 WORM config non-compliant")

    print("R2_WORM_OK: Object Lock enabled, COMPLIANCE/GOVERNANCE mode, >= 10-year retention")


def main():
    mock = "--mock-mode" in sys.argv
    mock_file = None
    if "--mock-file" in sys.argv:
        idx = sys.argv.index("--mock-file")
        mock_file = sys.argv[idx + 1]

    if mock:
        if not mock_file:
            _fail("--mock-mode requires --mock-file <path>")
        payload = json.loads(Path(mock_file).read_text(encoding="utf-8"))
        _check(payload)
        return

    # Live mode: would call S3/R2 GetBucketObjectLockConfiguration.
    # No boto3/CLI available in this runner; require explicit payload.
    _fail("live R2 mode requires boto3; use --mock-mode --mock-file <payload.json> in CI")


if __name__ == "__main__":
    main()
