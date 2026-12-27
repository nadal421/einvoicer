import json, os, subprocess, sys, tempfile

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "verify_r2_worm_config.py")

COMPLIANT = {
    "ObjectLockEnabled": "Enabled",
    "DefaultRetention": {"Mode": "COMPLIANCE", "Days": 3650},
}
GOVERNANCE_COMPLIANT = {
    "ObjectLockEnabled": "Enabled",
    "DefaultRetention": {"Mode": "GOVERNANCE", "Years": 10},
}
NON_COMPLIANT_LOCK_OFF = {
    "ObjectLockEnabled": "Disabled",
    "DefaultRetention": {"Mode": "COMPLIANCE", "Days": 3650},
}
NON_COMPLIANT_MODE = {
    "ObjectLockEnabled": "Enabled",
    "DefaultRetention": {"Mode": "WARN", "Days": 3650},
}
NON_COMPLIANT_SHORT = {
    "ObjectLockEnabled": "Enabled",
    "DefaultRetention": {"Mode": "COMPLIANCE", "Days": 365},
}
MISSING_RETENTION = {
    "ObjectLockEnabled": "Enabled",
}


def _run(payload):
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as f:
        json.dump(payload, f)
    r = subprocess.run(
        [sys.executable, SCRIPT, "--mock-mode", "--mock-file", path],
        capture_output=True, text=True,
    )
    os.remove(path)
    return r


def test_compliant_pass():
    r = _run(COMPLIANT)
    assert r.returncode == 0, r.stderr
    assert "R2_WORM_OK" in r.stdout

def test_governance_compliant_pass():
    r = _run(GOVERNANCE_COMPLIANT)
    assert r.returncode == 0, r.stderr

def test_lock_off_fail():
    r = _run(NON_COMPLIANT_LOCK_OFF)
    assert r.returncode != 0
    assert "ObjectLockEnabled" in r.stdout

def test_bad_mode_fail():
    r = _run(NON_COMPLIANT_MODE)
    assert r.returncode != 0

def test_short_retention_fail():
    r = _run(NON_COMPLIANT_SHORT)
    assert r.returncode != 0
    assert "Days" in r.stdout or "10 years" in r.stdout

def test_missing_retention_fail():
    r = _run(MISSING_RETENTION)
    assert r.returncode != 0
