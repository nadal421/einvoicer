#!/usr/bin/env python3
"""p15: Export release provenance.

Records exact Python version, dependency lock hashes, test counts, and artifact
SHA-256 digests into .artifacts/provenance_p15.json for release traceability.
"""
import hashlib, json, os, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".artifacts" / "provenance_p15.json"


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _run(cmd):
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)
        return out.strip()
    except Exception:
        return None


def build_provenance():
    artifacts = {}
    for p in sorted(ROOT.glob(".artifacts/*")):
        if p.is_file():
            artifacts[p.name] = _sha256_file(p)

    # Test counts from last pytest run (re-run quick tally of test files)
    test_files = []
    for pat in ["tests/*", "packages/*/tests/*"]:
        test_files += [str(p) for p in ROOT.glob(pat) if p.suffix == ".py"]

    provenance = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version,
        "git_commit": _run(["git", "rev-parse", "HEAD"]),
        "git_tag": _run(["git", "describe", "--tags", "--exact-match"]) or None,
        "dependency_lock_hash": _sha256_file(ROOT / "package-lock.json") if (ROOT / "package-lock.json").exists() else None,
        "requirements_hash": _sha256_file(ROOT / "requirements.txt") if (ROOT / "requirements.txt").exists() else None,
        "test_files": sorted(test_files),
        "artifact_digests": artifacts,
        "schema": "provenance_p15_v1",
    }
    OUT.write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    return provenance


def main():
    prov = build_provenance()
    print(f"PROVENANCE_OK: {OUT}")
    print(f"  python: {prov['python_version'].split()[0]}")
    print(f"  commit: {prov['git_commit']}")
    print(f"  test files: {len(prov['test_files'])}")
    print(f"  artifacts hashed: {len(prov['artifact_digests'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
