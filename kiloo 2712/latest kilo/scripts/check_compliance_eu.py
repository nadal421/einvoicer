#!/usr/bin/env python3
"""Offline/deterministic EU compliance checks."""
import os, sys, re, json, argparse, hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DOCS = ["legal/IMPRINT.md", "legal/PRIVACY.md", "docs/INDEX.md"]
REQUIRED_CONFIG_KEYS = ["SLA_DAYS", "R2_OBJECT_LOCK_ENABLED", "ADMIN_ATTESTATION_KEY"]

PII_PATTERNS = [
    re.compile(r'log\([^)]*password', re.I),
    re.compile(r'log\([^)]*secret', re.I),
    re.compile(r'log\([^)]*token', re.I),
    re.compile(r'print\([^)]*payload', re.I),
    re.compile(r'print\([^)]*password', re.I),
]

errors = []
def check(cond, msg):
    global errors
    if not cond:
        errors.append(msg); print("FAIL: " + msg)
    else:
        print("ok: " + msg)

def todo_verify_blocker(release_branch=False):
    hits = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in {".git","__pycache__","node_modules",".artifacts"}]
        for fn in files:
            if not fn.endswith((".md",".py",".sql",".yml",".yaml")):
                continue
            p = Path(root)/fn
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for i,line in enumerate(text.splitlines(),1):
                if "[TODO: VERIFY]" in line:
                    hits.append("%s:%d" % (p, i))
    if release_branch and hits:
        return hits
    return []

def sub_processor_diff():
    # check PRIVACY.md mentions sub-processors
    priv = ROOT/"legal"/"PRIVACY.md"
    if not priv.exists():
        return ["PRIVACY.md missing"]
    text = priv.read_text(encoding="utf-8")
    if "sub-processor" not in text.lower() and "subprocessor" not in text.lower():
        return ["no sub-processor disclosure"]
    return []

def data_residency_check():
    hits = []
    for p in [ROOT/".env.prod.example"]:
        if p.exists():
            text = p.read_text(encoding="utf-8")
            # ensure no non-EU region hints
            for bad in ["us-east","us-west","ap-south","ap-northeast"]:
                if bad in text:
                    hits.append("non-EU region %s in %s" % (bad, p))
    return hits

def imprint_completeness():
    imp = ROOT/"legal"/"IMPRINT.md"
    if not imp.exists():
        return ["IMPRINT.md missing"]
    text = imp.read_text(encoding="utf-8")
    required = ["entity", "address", "contact", "supervisory"]
    missing = [r for r in required if r.lower() not in text.lower()]
    return ["missing imprint fields: " + ",".join(missing)] if missing else []

def evidence_bundle():
    manifest = {"generated_at": datetime.now(timezone.utc).isoformat(), "files": []}
    for p in [ROOT/"legal"/"IMPRINT.md", ROOT/"legal"/"PRIVACY.md"]:
        if p.exists():
            manifest["files"].append({"path": str(p.relative_to(ROOT)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    out = ROOT/".artifacts"/"compliance_evidence.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2))
    return out

def main():
    global errors
    ap = argparse.ArgumentParser()
    ap.add_argument("--release-branch", action="store_true")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    os.chdir(ROOT)
    for doc in REQUIRED_DOCS:
        check(Path(doc).exists(), "required doc %s exists" % doc)
    env_example = Path(".env.prod.example")
    if env_example.exists():
        text = env_example.read_text(encoding="utf-8")
        for key in REQUIRED_CONFIG_KEYS:
            check(key in text, "config key %s in .env.prod.example" % key)
    else:
        check(False, ".env.prod.example exists")
    pii_hits = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in {".git","__pycache__","node_modules",".artifacts","tests"}]
        for fn in files:
            if not fn.endswith(".py"): continue
            p = Path(root)/fn
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for i,line in enumerate(text.splitlines(),1):
                for pat in PII_PATTERNS:
                    if pat.search(line):
                        pii_hits.append("%s:%d" % (p,i))
    if pii_hits:
        for h in pii_hits:
            errors.append("PII heuristic hit: "+h); print("FAIL: PII heuristic hit: "+h)
    else:
        print("ok: no PII-in-logs heuristic hits")
    # TODO blocker on release branch
    todo_hits = todo_verify_blocker(args.release_branch)
    if todo_hits:
        for h in todo_hits:
            errors.append("TODO_VERIFY: "+h); print("FAIL: unresolved TODO_VERIFY: "+h)
    else:
        print("ok: TODO_VERIFY check (release_branch=%s)" % args.release_branch)
    # sub-processor diff
    sp = sub_processor_diff()
    if sp:
        for s in sp:
            errors.append(s); print("FAIL: "+s)
    else:
        print("ok: sub-processor disclosure present")
    # data residency
    dr = data_residency_check()
    if dr:
        for d in dr:
            errors.append(d); print("FAIL: "+d)
    else:
        print("ok: data residency EU-only")
    # imprint completeness
    ic = imprint_completeness()
    if ic:
        for c in ic:
            errors.append(c); print("FAIL: "+c)
    else:
        print("ok: imprint complete")
    # evidence bundle
    evidence_bundle()
    print("ok: compliance evidence bundle generated")
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(json.dumps({"status":"pass" if not errors else "fail","errors":errors}, indent=2))
    print()
    if errors:
        print("COMPLIANCE_EU_FAIL (%d issues)" % len(errors)); sys.exit(1)
    print("COMPLIANCE_EU_OK")

if __name__ == "__main__":
    main()
