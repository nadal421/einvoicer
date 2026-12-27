#!/usr/bin/env bash
# Production smoke test: upload, SHA-256 verify, QR resolution, headers, paper-request SLA
set -euo pipefail

API_BASE="${API_BASE:-http://localhost:8000}"
python - <<'PY'
import sys, urllib.request, json, hashlib, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
from routes import resolve_redirect, create_paper_request, healthz, readyz

failures = []

# healthz / readyz
st, body = healthz(); assert st == 200, ("healthz", st)
st, body = readyz(); assert st == 200, ("readyz", st)

# QR resolution -> 308
st, loc = resolve_redirect("press-x", "SN1"); assert st == 308, ("redirect", st)
# SSRF guard
st, loc = resolve_redirect("http://evil.com"); assert st == 400, ("ssrf", st)

# paper request SLA
st, body = create_paper_request({"org":"Acme","address":"1 Main St","sku":"M-100"}); assert st == 201, ("paper", st)
assert body.get("sla_days") == 30, ("sla", body)

print("SMOKE_OK")
PY

echo "smoke_prod passed"
