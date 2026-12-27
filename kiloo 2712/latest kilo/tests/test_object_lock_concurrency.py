import sys, os, threading
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "storage", "src"))
from object_lock import ObjectLockStorage


def test_concurrent_overwrite_locked_object_worm_respected():
    """Multiple threads try to overwrite a locked object; WORM must hold."""
    storage = ObjectLockStorage(object_lock_enabled=True)
    key = "vault/acme/M-100/1.0.0/en/manual.pdf"
    data = b"%PDF-1.4 locked content"

    manifest = storage.put_object(key, data, retention_days=3650, rule_version="rv1")
    original_sha = manifest["sha256"]

    errors = []
    results = []
    lock = threading.Lock()

    def worker(i):
        try:
            # Try to overwrite (should fail - WORM locked)
            try:
                storage.put_object(key, b"%PDF-1.4 tampered", retention_days=3650, rule_version="rv2")
                results.append(("overwrite_succeeded", i))
            except ValueError as e:
                if "WORM retention lock" in str(e):
                    results.append(("overwrite_rejected", i))
                else:
                    errors.append(f"unexpected error: {e}")

            # Try to delete (should fail - WORM locked)
            try:
                storage.delete_object(key)
                results.append(("delete_succeeded", i))
            except ValueError as e:
                if "WORM retention lock" in str(e):
                    results.append(("delete_rejected", i))
                else:
                    errors.append(f"unexpected error: {e}")
        except Exception as e:
            errors.append(str(e))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(50)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # WORM must be respected: no successful overwrites or deletes
    assert not any(r[0] in ("overwrite_succeeded", "delete_succeeded") for r in results), f"WORM violated: {results}"
    assert not errors, errors[:5]

    # Object must still be intact
    m = storage._manifests[key]
    assert m["sha256"] == original_sha, "object was modified despite WORM lock"
    assert m["rule_version"] == "rv1", "rule_version was changed despite WORM lock"

    print(f"CONCURRENT_WORM_OK: {len(results)} operations all rejected, object intact")


def test_concurrent_delete_after_unlock():
    """Delete succeeds only after object is no longer locked (short retention)."""
    storage = ObjectLockStorage(object_lock_enabled=True)
    key = "vault/acme/M-200/1.0.0/en/manual.pdf"
    storage.put_object(key, b"%PDF-1.4 short retention", retention_days=0, rule_version="rv1")

    # With retention_days=0, retention_until is now, so object is immediately unlocked
    # (or very nearly). Delete should succeed.
    assert storage.delete_object(key) is True
    assert key not in storage._manifests


def test_no_temp_files_after_concurrent_ops():
    """No partial temp files left on disk after concurrent object_lock operations."""
    storage = ObjectLockStorage(object_lock_enabled=True)
    key = "vault/acme/M-300/1.0.0/en/manual.pdf"

    errors = []
    def worker(i):
        try:
            for j in range(10):
                k = f"vault/acme/M-300/1.0.0/en/doc_{i}_{j}.pdf"
                try:
                    storage.put_object(k, b"%PDF-1.4 data", retention_days=3650, rule_version="rv1")
                except ValueError:
                    pass  # WORM or path issues, expected in some cases
                try:
                    storage.delete_object(k)
                except ValueError:
                    pass
        except Exception as e:
            errors.append(str(e))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert not errors, errors[:5]

    # Verify no temp files were created in the workspace
    temp_files = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", ".artifacts")]
        for f in files:
            if f.endswith((".tmp", ".temp", ".part", ".~tmp")):
                temp_files.append(os.path.join(root, f))

    assert not temp_files, f"temp files found: {temp_files[:5]}"
    print("NO_TEMP_FILES_OK: no partial temp files after concurrent operations")
