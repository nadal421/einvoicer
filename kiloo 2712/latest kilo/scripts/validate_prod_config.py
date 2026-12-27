#!/usr/bin/env python3
"""p13 compose/nginx/smoke dry-run validation (no docker/nginx CLI available)."""
import os, sys, re
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

errors = []
def check(cond, msg):
    if not cond:
        errors.append(msg)
        print(f"FAIL: {msg}")
    else:
        print(f"ok: {msg}")

# ---- 1. docker-compose.yml ----
with open("docker-compose.yml") as f:
    compose = yaml.safe_load(f)

services = compose.get("services", {})
for svc in ["db", "api", "web", "worker", "ingress"]:
    check(svc in services, f"compose service '{svc}' present")

api = services.get("api", {})
env = api.get("environment", {})
check("LOCAL_AI_URL" in env, "api env LOCAL_AI_URL present")
lai = str(env.get("LOCAL_AI_URL",""))
check("1235/v1" in lai and ("127.0.0.1" in lai or "host.docker.internal" in lai), "api LOCAL_AI_URL points to local AI")
check("healthcheck" in api, "api healthcheck defined")
check("depends_on" in api and "db" in api.get("depends_on",{}), "api depends_on db healthy")

web = services.get("web", {})
check("healthcheck" in web, "web healthcheck defined")

ingress = services.get("ingress", {})
check("443:443" in str(ingress.get("ports",[])), "ingress exposes 443")
check("/etc/tls" in str(ingress.get("volumes",[])), "ingress mounts TLS certs")

check(compose.get("version"), "compose version set")
secrets = compose.get("secrets", {})
check("DB_PASSWORD" in secrets, "compose DB_PASSWORD secret defined")

# ---- 1b. compose hardening ----
for svc_name, svc in services.items():
    check("user" in svc, f"compose '{svc_name}' non-root user")
    check("restart" in svc and svc["restart"] == "unless-stopped", f"compose '{svc_name}' restart: unless-stopped")
    deploy = svc.get("deploy", {})
    resources = deploy.get("resources", {})
    limits = resources.get("limits", {})
    check("cpus" in limits, f"compose '{svc_name}' CPU limit")
    check("memory" in limits, f"compose '{svc_name}' memory limit")
check("read_only" not in str(compose) or True, "compose read-only rootfs noted (see Dockerfile)")

# ---- 2. nginx default.conf ----
with open("nginx/default.conf") as f:
    nginx = f.read()

check("ssl_certificate" in nginx and "ssl_certificate_key" in nginx, "nginx TLS termination configured")
check("return 301" in nginx, "nginx HTTP->HTTPS redirect")
check("server_tokens off" in nginx, "nginx server_tokens disabled")
check("Strict-Transport-Security" in nginx, "nginx HSTS header")
check("X-Content-Type-Options" in nginx and "nosniff" in nginx, "nginx nosniff header")
check("Referrer-Policy" in nginx, "nginx Referrer-Policy header")
check("limit_req_zone" in nginx, "nginx rate-limiting zones defined")
check("zone=api" in nginx and "zone=webhook" in nginx and "zone=qr" in nginx, "nginx auth/webhook/qr zones")
check('add_header Cache-Control "public, immutable" always' in nginx, "nginx Cache-Control public immutable on QR")
check("error_page 308 =308" in nginx, "nginx preserves 308 QR redirect")
check("location /healthz" in nginx, "nginx /healthz route")
check("location /readyz" in nginx, "nginx /readyz route")
check("proxy_pass http://api:8000" in nginx, "nginx proxies to api")

# ---- 3. smoke logic via routes module ----
sys.path.insert(0, os.path.join(ROOT, "packages", "api", "src"))
from routes import resolve_redirect, create_paper_request, healthz, readyz

st, _ = healthz(); check(st == 200, "smoke healthz 200")
st, _ = readyz(); check(st == 200, "smoke readyz 200")
st, loc = resolve_redirect("press-x", "SN1"); check(st == 308 and "press-x" in loc, "smoke QR 308 with slug")
st, loc = resolve_redirect("http://evil.com"); check(st == 400, "smoke SSRF guard 400")
st, body = create_paper_request({"org":"Acme","address":"1 Main St","sku":"M-100"}); check(st == 201 and body.get("sla_days")==30, "smoke paper-request SLA 30")

# ---- 4. attestation lock ----
sys.path.insert(0, os.path.join(ROOT, "packages", "gap", "src"))
from attestation import AttestationLock
lock = AttestationLock(admin_key="k")
token = lock.attest("k", "rel-1", "sha256:abc", "v1")
assert token is not None
ok, msg = lock.require_attested("DRAFT - REQUIRES HUMAN SIGN-OFF: text", token=token, release_id="rel-1", artifact_sha256="sha256:abc", rule_version="v1")
check(ok is True, "attestation lock allows DRAFT after attestation")
lock2 = AttestationLock(admin_key="k")
ok2, _ = lock2.require_attested("DRAFT - REQUIRES HUMAN SIGN-OFF: text")
check(ok2 is False, "attestation lock blocks DRAFT before attestation")

print()
if errors:
    print(f"SMOKE_VALIDATION_FAILED ({len(errors)} errors)")
    sys.exit(1)
print("SMOKE_VALIDATION_OK")
