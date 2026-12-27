import sys, os, tempfile, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from adapter import StorageAdapter

def test_upload_verify_bundle():
    d = tempfile.mkdtemp()
    s = StorageAdapter(d)
    data = b"%PDF-1.4\n" + b"x"*100
    digest, path = s.upload("1","m","v1","en", data)
    assert s.verify("1","m","v1","en")
    bp = os.path.join(d,"bundle.zip")
    s.build_bundle("1","m","v1","en", bp)
    assert os.path.exists(bp)

def test_tamper():
    d = tempfile.mkdtemp()
    s = StorageAdapter(d)
    data = b"%PDF-1.4\n" + b"x"*100
    s.upload("1","m","v1","en", data)
    path = s._key_path("1","m","v1","en")
    b = bytearray(path.read_bytes()); b[5] ^= 1; path.write_bytes(b)
    assert not s.verify("1","m","v1","en")

def test_path_traversal():
    d = tempfile.mkdtemp()
    s = StorageAdapter(d)
    try:
        s.upload("1","../x","v1","en", b"%PDF")
        assert False
    except ValueError:
        pass
