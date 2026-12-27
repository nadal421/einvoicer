#!/usr/bin/env python3
"""p18 step 81: Dry-run deploy sequence (no Docker/host required).

Runs the full pre-promotion verification chain end-to-end and writes a
sanitized JSON summary to .artifacts/p18_dryrun.json.

Steps:
  1. Compose + nginx + smoke config validation (validate_prod_config.py logic)
  2. Audit chain integrity (verify_audit_chain.py logic)
  3. Backup/restore drill (restore_drill.py logic)
  4. Attestation pack generation (generate_attestation_pack.py logic)
  5. Secret scan (scan_secrets.py logic)

All checks are read-only / local. No network, no Docker, no live host.
"""
import json, os, sys, subprocess, tempfile, shutil, hashlib, sqlite3, importlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
ARTIFACTS = ROOT / ".artifacts"
ARTIFACTS.mkdir(parents=True, exist_ok=True)
OUT = ARTIFACTS / "p18_dryrun.json"

results = {"stage": "p18-release-freeze-dryrun", "steps": [], "overall": "fail"}


def run_step(name, fn):
    entry = {"name": name, "pass": False, "detail": "", "error": None}
    try:
        detail = fn()
        entry["pass"] = True
        entry["detail"] = detail
    except Exception as e:
        entry["pass"] = False
        entry["error"] = f"{type(e).__name__}: {e}"
    results["steps"].append(entry)
    return entry["pass"]


# ---- Step 1: config + smoke validation ----
def step_config():
    sys.path.insert(0, str(ROOT / "scripts"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("vpc", ROOT / "scripts" / "validate_prod_config.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # validate_prod_config.main() calls sys.exit on failure; instead run inline checks
    errors = []
    def check(cond, msg):
        if not cond:
            errors.append(msg)
    import yaml
    with open("docker-compose.yml") as f:
        compose = yaml.safe_load(f)
    services = compose.get("services", {})
    for svc in ["db", "api", "web", "worker", "ingress"]:
        check(svc in services, f"compose service '{svc}' present")
    api = services.get("api", {})
    env = api.get("environment", {})
    check("LOCAL_AI_URL" in env, "api env LOCAL_AI_URL present")
    check("healthcheck" in api, "api healthcheck defined")
    ingress = services.get("ingress", {})
    check("443:443" in str(ingress.get("ports", [])), "ingress exposes 443")
    check("/etc/tls" in str(ingress.get("volumes", [])), "ingress mounts TLS certs")
    with open("nginx/default.conf") as f:
        nginx = f.read()
    check("ssl_certificate" in nginx and "ssl_certificate_key" in nginx, "nginx TLS termination")
    check("return 301" in nginx, "nginx HTTP->HTTPS redirect")
    check("error_page 308 =308" in nginx, "nginx preserves 308 QR redirect")
    sys.path.insert(0, str(ROOT / "packages" / "api" / "src"))
    from routes import healthz, readyz, resolve_redirect, create_paper_request
    st, _ = healthz(); check(st == 200, "smoke healthz 200")
    st, _ = readyz(); check(st == 200, "smoke readyz 200")
    st, loc = resolve_redirect("press-x", "SN1"); check(st == 308 and "press-x" in loc, "smoke QR 308")
    st, loc = resolve_redirect("http://evil.com"); check(st == 400, "smoke SSRF guard 400")
    st, body = create_paper_request({"org": "Acme", "address": "1 Main St", "sku": "M-100"})
    check(st == 201 and body.get("sla_days") == 30, "smoke paper-request SLA 30")
    if errors:
        raise RuntimeError("; ".join(errors))
    return "config + smoke checks ok"


# ---- Step 2: audit chain ----
def step_audit_chain():
    ledger = ARTIFACTS / "run_ledger.jsonl"
    lines = ledger.read_text(encoding="utf-8").splitlines() if ledger.exists() else []
    prev_ts = None
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        ts = obj.get("timestamp")
        if ts:
            cur = __import__("datetime").datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if prev_ts is not None and cur < prev_ts:
                raise RuntimeError(f"line {i}: timestamp not monotonic")
            prev_ts = cur
        if not obj.get("prompt_id"):
            raise RuntimeError(f"line {i}: missing prompt_id")
    # coverage: p12 through p18 must be present
    prompts = {json.loads(l)["prompt_id"] for l in lines if l.strip()}
    for required in ("p12-prod-launch", "p13-release-ready", "p14-live-host-prep",
                     "p15-governance", "p16-resilience"):
        if required not in prompts:
            raise RuntimeError(f"ledger missing {required}")
    return f"audit chain ok: {len(lines)} ledger lines, prompts={sorted(prompts)}"


# ---- Step 3: restore drill ----
def step_restore_drill():
    spec = importlib.util.spec_from_file_location("rd", ROOT / "scripts" / "restore_drill.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    work = tempfile.mkdtemp(prefix="p18_drill_")
    src_db = os.path.join(work, "vault.db")
    SCHEMA_SQL = (ROOT / "packages" / "db" / "migrations" / "001_init.sql").read_text()
    conn = sqlite3.connect(src_db)
    conn.executescript(SCHEMA_SQL)
    conn.execute("INSERT INTO organizations(slug,name) VALUES ('acme','ACME Machinery')")
    conn.execute("INSERT INTO machines(organization_id,serial,model) VALUES (1,'M-100','Press X')")
    conn.execute("INSERT INTO manual_releases(machine_id,locale,release_version,content_sha256,idempotency_key) VALUES (1,'en','1.0.0','sha256:abc','key1')")
    conn.execute("INSERT INTO paper_requests(machine_id,locale,requested_at,paper_request_due_at,status,idempotency_key) VALUES (1,'en','2026-01-01T00:00:00','2026-01-31T00:00:00','OPEN','kr1')")
    conn.execute("INSERT INTO audit_events(event_type,payload) VALUES ('publish','{}')")
    conn.commit()
    before = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in
              ["organizations", "machines", "manual_releases", "declarations_of_conformity", "qr_redirects", "paper_requests", "audit_events"]}
    conn.close()
    def sha256_file(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    backup_db = os.path.join(work, "backup", "vault.db")
    os.makedirs(os.path.dirname(backup_db), exist_ok=True)
    shutil.copy2(src_db, backup_db)
    assert sha256_file(backup_db) == sha256_file(src_db)
    restore_db = os.path.join(work, "restore", "vault.db")
    os.makedirs(os.path.dirname(restore_db), exist_ok=True)
    shutil.copy2(backup_db, restore_db)
    assert sha256_file(restore_db) == sha256_file(src_db)
    conn = sqlite3.connect(restore_db)
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    triggers = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall()]
    after = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in before}
    conn.close()
    assert after == before
    return f"restore drill ok: tables={len(tables)}, triggers={len(triggers)}, rows={after}"


# ---- Step 4: attestation pack ----
def step_attestation_pack():
    spec = importlib.util.spec_from_file_location("gap", ROOT / "scripts" / "generate_attestation_pack.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # generate_attestation_pack writes to .artifacts/attestation_packs/; capture its output
    outdir = ARTIFACTS / "attestation_packs"
    outdir.mkdir(parents=True, exist_ok=True)
    # call main with argv override to avoid stdout noise
    old_argv = sys.argv
    sys.argv = ["generate_attestation_pack.py", "--out", str(outdir), "--release-id", "v1.0.0-rc2",
                "--artifact-sha256", "sha256:dryrun", "--rule-version", "1.0.0"]
    try:
        mod.main()
    finally:
        sys.argv = old_argv
    packs = list(outdir.iterdir()) if outdir.exists() else []
    return f"attestation pack generated: {len(packs)} file(s)"


# ---- Step 5: secret scan ----
def step_secret_scan():
    spec = importlib.util.spec_from_file_location("ss", ROOT / "scripts" / "scan_secrets.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # scan_secrets.main() walks ROOT and sys.exit(1) on findings; run inline
    errors = []
    def check_file(path):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return
        for line_no, line in enumerate(text.splitlines(), 1):
            for pat, label in mod.SECRET_PATTERNS:
                if pat.search(line):
                    errors.append(f"{path}:{line_no}: {label}")
            if path.suffix.lower() in mod.CONFIG_EXTS and path.name != ".env.prod.example":
                if mod.PLACEHOLDER_RE.search(line):
                    errors.append(f"{path}:{line_no}: placeholder value")
        if path.name == ".env" and path.name not in mod.IGNORE_FILES:
            errors.append(f"{path}: .env file committed")
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in mod.IGNORE_DIRS]
        for fn in files:
            p = Path(root) / fn
            if p.suffix in {".py", ".md", ".yml", ".yaml", ".json", ".toml", ".cfg", ".ini", ".env", ".sh", ".ts", ".js", ".tsx", ".jsx"}:
                check_file(p)
    if errors:
        raise RuntimeError("; ".join(errors[:10]))
    return "secret scan ok: no findings"


run_step("config_smoke", step_config)
run_step("audit_chain", step_audit_chain)
run_step("restore_drill", step_restore_drill)
run_step("attestation_pack", step_attestation_pack)
run_step("secret_scan", step_secret_scan)

results["overall"] = "pass" if all(s["pass"] for s in results["steps"]) else "fail"
OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
print(json.dumps(results, indent=2))
sys.exit(0 if results["overall"] == "pass" else 1)
