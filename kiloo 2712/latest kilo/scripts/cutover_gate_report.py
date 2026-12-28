#!/usr/bin/env python3
"""Aggregate all gate artifacts into a single pre-cutover release readiness report."""
import json, sys, os
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / ".artifacts"

GATES = [
    "run_ledger.jsonl",
    "p18_ai_review.json",
]

def main():
    report = {"generated_at": datetime.now(timezone.utc).isoformat(), "gates": [], "overall": "UNKNOWN"}
    all_ok = True
    for g in GATES:
        p = ART / g
        status = "present" if p.exists() else "missing"
        report["gates"].append({"name": g, "status": status})
        if not p.exists():
            all_ok = False
    report["overall"] = "READY" if all_ok else "NOT_READY"
    out = ART / "cutover_gate_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    sys.exit(0 if all_ok else 1)

if __name__ == "__main__":
    main()
