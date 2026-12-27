import hashlib, json, os
from pathlib import Path
from datetime import datetime, timezone

class ObjectLockStorage:
    def __init__(self, provider="r2", endpoint=None, access_key=None, secret_key=None, bucket=None, object_lock_enabled=True):
        self.provider = provider
        self.endpoint = endpoint
        self.access_key = access_key
        self.secret_key = secret_key
        self.bucket = bucket
        self.object_lock_enabled = object_lock_enabled

    def key_path(self, org_id, machine_slug, version, locale):
        for part in (org_id, machine_slug, version, locale):
            if ".." in str(part) or "/" in str(part) or "\\" in str(part):
                raise ValueError("path traversal")
        return f"vault/{org_id}/{machine_slug}/{version}/{locale}/manual.pdf"

    def put_object(self, key, data: bytes, retention_days=3650):
        if not data.startswith(b"%PDF"):
            raise ValueError("bad pdf magic")
        if ".." in key or key.startswith("/") or "\\" in key:
            raise ValueError("path traversal")
        digest = hashlib.sha256(data).hexdigest()
        # WORM: Object Lock retention enforced at bucket level (+10 years = retention_until)
        retention_until = datetime.now(timezone.utc).replace(microsecond=0)
        from datetime import timedelta
        retention_until = retention_until + timedelta(days=retention_days)
        return {
            "key": key,
            "sha256": digest,
            "size": len(data),
            "provider": self.provider,
            "bucket": self.bucket,
            "object_lock_enabled": self.object_lock_enabled,
            "retention_until": retention_until.isoformat(),
            "mime": "application/pdf",
        }

    def verify_object(self, key, data: bytes, manifest: dict):
        return hashlib.sha256(data).hexdigest() == manifest.get("sha256")
