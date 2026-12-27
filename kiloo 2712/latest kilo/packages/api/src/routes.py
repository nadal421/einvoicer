import json, time, hmac, hashlib
from collections import defaultdict, deque

_RATE_LIMITS = defaultdict(deque)

def _rate_limited(key, limit=100, window=60):
    now = time.time()
    dq = _RATE_LIMITS[key]
    while dq and dq[0] < now - window:
        dq.popleft()
    if len(dq) >= limit:
        return True
    dq.append(now)
    return False

def healthz():
    return (200, {"status":"ok"})

def readyz():
    return (200, {"status":"ready"})

def resolve_redirect(slug, serial=None, client_ip=None):
    if client_ip and _rate_limited("redirect:"+client_ip, limit=200, window=60):
        return (429, {"error":"rate limited"})
    if not slug or ".." in slug or "/" in slug or "\\" in slug:
        return (400, {"error":"invalid slug"})
    # SSRF guard: only internal manual paths, no external URLs
    if slug.startswith("http") or slug.startswith("//"):
        return (400, {"error":"external slug not allowed"})
    loc = f"/manual/{slug}" + (f"/{serial}" if serial else "")
    return (308, loc)

def _verify_webhook_signature(payload, sig, secret):
    mac = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(mac, sig)

def create_paper_request(payload, secret=None, sig=None, idempotency_key=None, seen_keys=None):
    if seen_keys is None:
        seen_keys = set()
    if idempotency_key:
        if idempotency_key in seen_keys:
            return (409, {"error":"duplicate idempotency key"})
        seen_keys.add(idempotency_key)
    required = ["org","address","sku"]
    for r in required:
        if r not in payload:
            return (400, {"error":"missing "+r})
    # webhook signature check if provided
    if secret and sig:
        payload_str = json.dumps(payload, sort_keys=True)
        if not _verify_webhook_signature(payload_str, sig, secret):
            return (401, {"error":"invalid webhook signature"})
    return (201, {"status":"OPEN","sla_days":30,"idempotency_key":idempotency_key})

def export_csv(rows):
    return "id,slug,status\n" + "\n".join(f"{r['id']},{r['slug']},{r['status']}" for r in rows)
