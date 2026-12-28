import json, time, hmac, hashlib, re, os, sqlite3, sys, importlib.util, unicodedata
from collections import defaultdict, deque
from urllib.parse import unquote

# Load shared_py structured logging directly from file to avoid stdlib 'logging' collision
_logging_path = os.path.join(os.path.dirname(__file__), "..", "..", "shared_py", "src", "logging.py")
_spec = importlib.util.spec_from_file_location("vault_logging_r", _logging_path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
_slog = _mod.log

def _log(component, event, level="info", correlation_id=None, **fields):
    if _slog:
        _slog(component, event, level=level, correlation_id=correlation_id, **fields)

_RATE_LIMITS = defaultdict(deque)

# SSRF: private IP ranges + loopback + link-local + IPv4-mapped IPv6
_SSRF_PRIVATE_RE = re.compile(
    r"(127\.|10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.|169\.254\.|\[::1\]|\[fe80:|localhost"
    r"|::ffff:127\.|::ffff:10\.|::ffff:192\.168\.|::ffff:172\.(1[6-9]|2[0-9]|3[01])\.)",
    re.I,
)

# Unicode homoglyphs that look like ASCII characters used in schemes/hosts
_HOMOGLYPH_MAP = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0456": "i", "\u0458": "j", "\u04bb": "h", "\u0501": "d",
})


def _normalize_slug(slug):
    """Normalize slug: decode (up to 3x), normalize Unicode, map homoglyphs."""
    decoded = slug
    for _ in range(3):
        prev = decoded
        decoded = unquote(decoded)
        if decoded == prev:
            break
    decoded = unicodedata.normalize("NFKC", decoded)
    decoded = decoded.translate(_HOMOGLYPH_MAP)
    return decoded


def _is_ssrf_dangerous(slug):
    if not slug:
        return False
    decoded = _normalize_slug(slug)
    low = decoded.lower()
    # Original prefix checks + URL-decoded scheme checks
    if slug.startswith("http") or slug.startswith("//"):
        return True
    if low.startswith(("http:", "https:", "ftp:", "file:")):
        return True
    # Private IP / loopback / link-local in URL form
    if _SSRF_PRIVATE_RE.search(decoded):
        return True
    # DNS rebinding: check for numeric IP patterns in host-like strings
    if re.search(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", decoded):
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
        _log("api", "ssrf_blocked", level="warn", slug=slug)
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
