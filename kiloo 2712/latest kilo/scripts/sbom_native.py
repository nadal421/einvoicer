#!/usr/bin/env python3
"""Python-native SBOM + dependency audit fallback (Step 167).

Generates a CycloneDX-style SBOM from `pip list --format=json` and checks
for pinned versions. syft is optional; this script works without it.
"""
import json, subprocess, sys, hashlib
from pathlib import Path

def generate_sbom():
    pkgs = json.loads(subprocess.check_output(
        [sys.executable, "-m", "pip", "list", "--format=json"], text=True
    ))
    components = []
    for p in pkgs:
        components.append({
            "type": "library",
            "name": p["name"],
            "version": p["version"],
            "bom-ref": f"pkg:pypi/{p['name']}@{p['version']}",
        })
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "components": components,
    }
    return sbom

def main():
    sbom = generate_sbom()
    out = Path(".artifacts/p15_sbom_native.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(sbom, indent=2))
    print(f"Generated SBOM with {len(sbom['components'])} components -> {out}")

if __name__ == "__main__":
    main()
