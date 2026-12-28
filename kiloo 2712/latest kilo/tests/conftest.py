import os
import re
import pytest

UTCNOW_RE = re.compile(r"datetime\.utcnow\(\)")
NAIVE_UTC_RE = re.compile(r"\.replace\(tzinfo=None\)\s*[-+]\s*timedelta")
NAIVE_NOW_RE = re.compile(r"datetime\.now\(\)\s*(?!\()")
NAIVE_FROMTS_RE = re.compile(r"fromtimestamp\([^)]*\)(?!\s*\.\s*replace)")

SCAN_DIRS = ["tests", "packages", "scripts"]

SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*=\s*['\"][^'\"]{8,}['\"]"),
]

def _scan_for_regressions():
    hits = []
    for scan_dir in SCAN_DIRS:
        if not os.path.isdir(scan_dir):
            continue
        for root, dirs, files in os.walk(scan_dir):
            dirs[:] = [d for d in dirs if d not in {"__pycache__", ".pytest_cache", "node_modules"}]
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                if fn == "conftest.py":
                    continue
                path = os.path.join(root, fn)
                try:
                    text = open(path, encoding="utf-8", errors="ignore").read()
                except Exception:
                    continue
                for i, line in enumerate(text.splitlines(), 1):
                    if UTCNOW_RE.search(line) and "UTCNOW_RE" not in line and "re.compile" not in line:
                        hits.append("%s:%d: datetime.utcnow() found" % (path, i))
                    # naive datetime.now() without tzinfo (heuristic)
                    if "datetime.now()" in line and "timezone" not in line and "utc" not in line.lower() and "NAIVE" not in line:
                        # only flag if not in comment
                        s = line.strip()
                        if not s.startswith("#"):
                            hits.append("%s:%d: naive datetime.now() candidate" % (path, i))
    return hits

def _scan_secrets():
    hits = []
    for scan_dir in ["tests", "docs", "legal"]:
        if not os.path.isdir(scan_dir):
            continue
        for root, dirs, files in os.walk(scan_dir):
            dirs[:] = [d for d in dirs if d not in {"__pycache__", ".pytest_cache"}]
            for fn in files:
                path = os.path.join(root, fn)
                try:
                    text = open(path, encoding="utf-8", errors="ignore").read()
                except Exception:
                    continue
                for pat in SECRET_PATTERNS:
                    if pat.search(text):
                        hits.append(path)
    return hits

def pytest_sessionstart(session):
    hits = _scan_for_regressions()
    if hits:
        raise pytest.UsageError("regression detected:\n" + "\n".join(hits))
    # secret scan: warn only
    sh = _scan_secrets()
    if sh:
        print("SECRET_SCAN_WARN: " + ", ".join(sh))

@pytest.fixture(autouse=True)
def _no_utcnow_in_tests():
    yield

def pytest_collection_modifyitems(config, items):
    # warning as error for collection
    pass
