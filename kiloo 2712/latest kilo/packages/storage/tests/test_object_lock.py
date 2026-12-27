import sys, os, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from object_lock import ObjectLockStorage
from datetime import datetime, timezone, timedelta

def test_put_verify_tamper():
    s = ObjectLockStorage(provider="r2", bucket="b", object_lock_enabled=True)
    data = b"%PDF-1.4\n" + b"x"*10
    m = s.put_object("vault/1/m/v1/en/manual.pdf", data)
    assert m["object_lock_enabled"] is True
    assert "retention_until" in m
    assert s.verify_object("vault/1/m/v1/en/manual.pdf", data, m)
    assert not s.verify_object("vault/1/m/v1/en/manual.pdf", b"%PDF-1.4\ntampered", m)

def test_path_traversal():
    s = ObjectLockStorage()
    try:
        s.put_object("../evil/manual.pdf", b"%PDF")
        assert False
    except ValueError:
        pass

def test_overwrite_rejected_while_locked():
    s = ObjectLockStorage(provider="r2", bucket="b", object_lock_enabled=True)
    data = b"%PDF-1.4\n" + b"x"*10
    m = s.put_object("vault/1/m/v1/en/manual.pdf", data)
    # retention_until is ~10 years in future -> overwrite blocked
    try:
        s.put_object("vault/1/m/v1/en/manual.pdf", b"%PDF-1.4\nnew")
        assert False, "overwrite should be blocked by retention lock"
    except ValueError as e:
        assert "WORM retention lock" in str(e)

def test_delete_rejected_while_locked():
    s = ObjectLockStorage(provider="r2", bucket="b", object_lock_enabled=True)
    data = b"%PDF-1.4\n" + b"x"*10
    m = s.put_object("vault/1/m/v1/en/manual.pdf", data)
    try:
        s.delete_object("vault/1/m/v1/en/manual.pdf", m)
        assert False, "delete should be blocked by retention lock"
    except ValueError as e:
        assert "WORM retention lock" in str(e)

def test_delete_allowed_after_retention_expired():
    s = ObjectLockStorage(provider="r2", bucket="b", object_lock_enabled=True)
    data = b"%PDF-1.4\n" + b"x"*10
    m = s.put_object("vault/1/m/v1/en/manual.pdf", data, retention_days=0)
    # force retention_until to the past
    m["retention_until"] = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    s._manifests["vault/1/m/v1/en/manual.pdf"] = m
    assert s.delete_object("vault/1/m/v1/en/manual.pdf", m) is True

def test_object_lock_disabled_allows_overwrite_delete():
    s = ObjectLockStorage(provider="r2", bucket="b", object_lock_enabled=False)
    data = b"%PDF-1.4\n" + b"x"*10
    m1 = s.put_object("vault/1/m/v1/en/manual.pdf", data)
    m2 = s.put_object("vault/1/m/v1/en/manual.pdf", b"%PDF-1.4\nnew")
    assert m2["sha256"] != m1["sha256"]
    assert s.delete_object("vault/1/m/v1/en/manual.pdf", m2) is True


def test_records_immutable_metadata():
    s = ObjectLockStorage(provider="r2", bucket="b", object_lock_enabled=True)
    data = b"%PDF-1.4\n" + b"x"*10
    m = s.put_object("vault/1/m/v1/en/manual.pdf", data, rule_version="rv-2023-1230")
    assert m["sha256"] == hashlib.sha256(data).hexdigest()
    assert m["retention_until"]
    assert m["rule_version"] == "rv-2023-1230"
    assert m["object_lock_enabled"] is True
