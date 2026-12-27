import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from object_lock import ObjectLockStorage

def test_put_verify():
    s = ObjectLockStorage(provider="r2", bucket="b", object_lock_enabled=True)
    data = b"%PDF-1.4\n" + b"x"*10
    m = s.put_object("vault/1/m/v1/en/manual.pdf", data)
    assert m["object_lock_enabled"] is True
    assert "retention_until" in m
    assert s.verify_object("vault/1/m/v1/en/manual.pdf", data, m)
    # tamper
    assert not s.verify_object("vault/1/m/v1/en/manual.pdf", b"%PDF-1.4\ntampered", m)

def test_path_traversal():
    s = ObjectLockStorage()
    try:
        s.put_object("../evil/manual.pdf", b"%PDF")
        assert False
    except ValueError:
        pass
