import hashlib, json, os
from pathlib import Path
from datetime import datetime, timezone, timedelta

class ObjectLockStorage:
    def __init__(self, provider="r2", endpoint=None, access_key=None, secret_key=None, bucket=None, object_lock_enabled=True):
        self.provider = provider
        self.endpoint = endpoint
        self.access_key = access_key
        self.secret_key = secret_key
        self.bucket = bucket
        self.object_lock_enabled = object_lock_enabled
        self._manifests = {}

    def key_path(self, org_id, machine_slug, version, locale):
        for part in (org_id, machine_slug, version, locale):
            if ".." in str(part) or "/" in str(part) or "\\" in str(part):
                raise ValueError("path traversal")
        return f"vault/{org_id}/{machine_slug}/{version}/{locale}/manual.pdf"

    def _retention_until(self, retention_days=3650):
        return (datetime.now(timezone.utc).replace(microsecond=0) + timedelta(days=retention_days)).isoformat()

    def _is_locked(self, manifest):
        if not self.object_lock_enabled:
            return False
        ru = manifest.get("retention_until")
        if not ru:
            return False
        return datetime.now(timezone.utc) < datetime.fromisoformat(ru)

    def put_object(self, key, data: bytes, retention_days=3650, rule_version=None):
        if not data.startswith(b"%PDF"):
            raise ValueError("bad pdf magic")
        if ".." in key or key.startswith("/") or "\\" in key:
            raise ValueError("path traversal")
        if key in self._manifests and self._is_locked(self._manifests[key]):
            raise ValueError("WORM retention lock: object immutable until retention_until")
        digest = hashlib.sha256(data).hexdigest()
        manifest = {
            "key": key,
            "sha256": digest,
            "rule_version": rule_version,
            "size": len(data),
            "provider": self.provider,
            "bucket": self.bucket,
            "object_lock_enabled": self.object_lock_enabled,
            "retention_until": self._retention_until(retention_days),
            "mime": "application/pdf",
        }
        self._manifests[key] = manifest
        return manifest

    def delete_object(self, key, manifest=None):
        m = manifest or self._manifests.get(key)
        if m and self._is_locked(m):
            raise ValueError("WORM retention lock: deletion blocked until retention_until")
        self._manifests.pop(key, None)
        return True

    def verify_object(self, key, data: bytes, manifest: dict):
        return hashlib.sha256(data).hexdigest() == manifest.get("sha256")
