import json, time, hmac, hashlib, re, os, sqlite3
from collections import defaultdict, deque
from urllib.parse import unquote

_RATE_LIMITS = defaultdict(deque)

_SSRF_PRIVATE_RE = re.compile(
    r"(127\.|10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.|169\.254\.|\[::1\]|\[fe80:|localhost)",
    re.I,
)


def _is_ssrf_dangerous(slug):
    if not slug:
        return False
    decoded = unquote(slug)
    low = decoded.lower()
    # Original prefix checks + URL-decoded scheme checks
    if slug.startswith("http") or slug.startswith("//"):
        return True
    if low.startswith(("http:", "https:", "ftp:", "file:")):
        return True
    # Private IP / loopback / link-local in URL form
    if _SSRF_PRIVATE_RE.search(decoded):
        return True
    return False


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

def readyz(db_path=None, check_env=False):
    checks = {"db": "ok", "disk": "ok", "env": "ok"}

    # DB check
    if db_path:
        try:
            conn = sqlite3.connect(db_path)
            conn.execute("SELECT 1").fetchone()
            conn.close()
        except Exception:
            checks["db"] = "fail"

    # Disk check (skip on platforms without statvfs)
    if hasattr(os, "statvfs"):
        try:
            st = os.statvfs(".")
            free = st.f_bavail * st.f_frsize
            total = st.f_blocks * st.f_frsize
            if total and free / total < 0.10:
                checks["disk"] = "low"
        except Exception:
            checks["disk"] = "unknown"

    # Env var check
    if check_env:
        for var in ("DATABASE_URL", "R2_ENDPOINT", "WEBHOOK_SECRET", "ENCRYPTION_KEY"):
            if not os.environ.get(var):
                checks["env"] = "missing"

    failures = {k: v for k, v in checks.items() if v in ("fail", "low", "missing")}
    if failures:
        return (503, {"status": "not ready", "checks": checks})
    return (200, {"status": "ready", "checks": checks})

def resolve_redirect(slug, serial=None, client_ip=None):
    if client_ip and _rate_limited("redirect:"+client_ip, limit=200, window=60):
        return (429, {"error":"rate limited"})
    if not slug or ".." in slug or "/" in slug or "\\" in slug:
        return (400, {"error":"invalid slug"})
    # SSRF guard: only internal manual paths, no external URLs or private IPs
    if _is_ssrf_dangerous(slug):
        return (400, {"error":"external slug not allowed"})
    loc = f"/manual/{slug}" + (f"/{serial}" if serial else "")
    return (308, loc)

def _verify_webhook_signature(payload, sig, secret):
    mac = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(mac, sig)

def create_paper_request(payload, secret=None, sig=None, idempotency_key=None, seen_keys=None,
                         correlation_id=None):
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
    result = {"status":"OPEN","sla_days":30,"idempotency_key":idempotency_key}
    if correlation_id:
        result["correlation_id"] = correlation_id
    return (201, result)

def export_csv(rows):
    return "id,slug,status\n" + "\n".join(f"{r['id']},{r['slug']},{r['status']}" for r in rows)
