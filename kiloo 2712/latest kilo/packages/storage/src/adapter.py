import hashlib, os, zipfile, io, json
from pathlib import Path

class StorageAdapter:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _key_path(self, org_id, machine_slug, version, locale, filename="manual.pdf"):
        # sanitize
        for part in (org_id, machine_slug, version, locale, filename):
            if ".." in str(part) or "/" in str(part) or "\\" in str(part):
                raise ValueError("path traversal")
        return self.root / "vault" / str(org_id) / machine_slug / version / locale / filename

    def upload(self, org_id, machine_slug, version, locale, data: bytes, expected_sha256=None):
        if not data.startswith(b"%PDF"):
            raise ValueError("bad pdf magic")
        h = hashlib.sha256()
        h.update(data)
        digest = h.hexdigest()
        if expected_sha256 and digest != expected_sha256:
            raise ValueError("sha mismatch")
        path = self._key_path(org_id, machine_slug, version, locale)
        if path.exists():
            raise ValueError("immutable: already exists")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        manifest = {
            "sha256": digest,
            "mime": "application/pdf",
            "size": len(data),
            "locale": locale,
            "timestamp": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        }
        (path.parent / "manifest.json").write_text(json.dumps(manifest))
        return digest, path

    def verify(self, org_id, machine_slug, version, locale):
        path = self._key_path(org_id, machine_slug, version, locale)
        data = path.read_bytes()
        manifest = json.loads((path.parent / "manifest.json").read_text())
        return hashlib.sha256(data).hexdigest() == manifest["sha256"]

    def build_bundle(self, org_id, machine_slug, version, locale, out_path):
        path = self._key_path(org_id, machine_slug, version, locale)
        data = path.read_bytes()
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("manual.pdf", data)
            z.writestr("manifest.json", (path.parent / "manifest.json").read_text())
        return out_path
