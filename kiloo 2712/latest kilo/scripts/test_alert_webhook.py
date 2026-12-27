#!/usr/bin/env python3
"""p14: Webhook alert dry-run.

Sends a signed non-secret payload to OVERDUE_ALERT_WEBHOOK.
Mockable locally: set OVERDUE_ALERT_WEBHOOK to a local test listener URL.
Exits non-zero only if the webhook URL is malformed (fail-closed on config);
network failures are reported but not fatal (graceful degradation).
"""
import json
import os
import sys
from urllib.parse import urlparse

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages" / "api" / "src"))
import sla  # noqa: E402


def main():
    webhook_url = os.environ.get("OVERDUE_ALERT_WEBHOOK", "")
    if not webhook_url:
        print("ALERT_WEBHOOK_SKIP: OVERDUE_ALERT_WEBHOOK not set")
        return 0

    parsed = urlparse(webhook_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        print(f"ALERT_WEBHOOK_FAIL: malformed URL {webhook_url}")
        return 1

    payload = {
        "event": "paper_request_overdue",
        "request_id": "dry-run-001",
        "machine_id": 1,
        "locale": "en",
        "overdue_days": 1,
    }

    result = sla.send_overdue_alert(webhook_url, payload, timeout=5)
    print(json.dumps(result))
    if not result["sent"]:
        print(f"ALERT_WEBHOOK_WARN: not delivered ({result.get('error')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
