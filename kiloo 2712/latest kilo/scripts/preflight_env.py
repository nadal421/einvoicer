#!/usr/bin/env python3
"""p14: Production environment preflight validation.

Validates every required key in .env.prod.example:
  - non-empty values
  - format / length checks
  - no placeholder strings (CHANGE_ME, <account>, etc.)
  - secret entropy + placeholder rejection for ENCRYPTION_KEY, WEBHOOK_SECRET,
    ADMIN_ATTESTATION_KEY
Exits non-zero on any failure (fail-closed).
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PLACEHOLDER_TOKENS = ("CHANGE_ME", "<account>", "CHANGE_ME_32_BYTE_KEY")

# Required keys with (min_length, must_be_url, must_not_contain_placeholder)
REQUIRED_KEYS = {
    "TLS_CERT_PATH": (1, False),
    "TLS_KEY_PATH": (1, False),
    "DATABASE_URL": (10, True),
    "DB_HOST": (1, False),
    "DB_PORT": (1, False),
    "DB_USER": (1, False),
    "DB_PASSWORD": (8, False),
    "DB_NAME": (1, False),
    "WEBHOOK_SECRET": (16, False),
    "STRIPE_WEBHOOK_SECRET": (16, False),
    "OBJECT_STORAGE_PROVIDER": (1, False),
    "R2_ENDPOINT": (10, True),
    "R2_ACCESS_KEY_ID": (8, False),
    "R2_SECRET_ACCESS_KEY": (16, False),
    "R2_BUCKET": (3, False),
    "LOCAL_AI_URL": (10, True),
    "APP_ENV": (1, False),
    "PORT": (1, False),
    "ENCRYPTION_KEY": (32, False),
    "SLA_DAYS": (1, False),
    "OVERDUE_ALERT_WEBHOOK": (10, True),
    "ADMIN_ATTESTATION_KEY": (16, False),
}

SECRET_KEYS = ("ENCRYPTION_KEY", "WEBHOOK_SECRET", "ADMIN_ATTESTATION_KEY")


def _is_placeholder(value):
    v = value.strip()
    if not v:
        return True, "empty value"
    for token in PLACEHOLDER_TOKENS:
        if token in v:
            return True, f"contains placeholder token '{token}'"
    return False, ""


def _entropy_ok(value):
    """Basic entropy check: reject keys that are all-same-char or trivially weak."""
    v = value.strip()
    if len(set(v)) < 8:
        return False, "low character diversity"
    # must contain at least two of: upper, lower, digit, symbol
    classes = sum(
        [
            any(c.isupper() for c in v),
            any(c.islower() for c in v),
            any(c.isdigit() for c in v),
            any(not c.isalnum() for c in v),
        ]
    )
    if classes < 2:
        return False, "insufficient character class variety"
    return True, ""


def load_env(path):
    env = {}
    if not Path(path).exists():
        return env
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, _, v = line.partition("=")
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def validate(env_path=".env.prod"):
    env = load_env(env_path)
    errors = []

    for key, (min_len, must_be_url) in REQUIRED_KEYS.items():
        value = env.get(key, "")
        ok, reason = _is_placeholder(value)
        if not ok:
            errors.append(f"{key}: {reason}")
            continue
        if len(value) < min_len:
            errors.append(f"{key}: too short (min {min_len}, got {len(value)})")
        if must_be_url:
            if not (value.startswith("http://") or value.startswith("https://")):
                errors.append(f"{key}: must be a http(s) URL")

    for key in SECRET_KEYS:
        value = env.get(key, "")
        ok, reason = _is_placeholder(value)
        if not ok:
            errors.append(f"{key}: {reason}")
            continue
        ok, reason = _entropy_ok(value)
        if not ok:
            errors.append(f"{key}: {reason}")

    # PORT must be an integer in valid range
    port = env.get("PORT", "")
    if port:
        try:
            p = int(port)
            if not (1 <= p <= 65535):
                errors.append(f"PORT: out of range ({p})")
        except ValueError:
            errors.append(f"PORT: not an integer ({port})")

    # SLA_DAYS integer > 0
    sla = env.get("SLA_DAYS", "")
    if sla:
        try:
            s = int(sla)
            if s <= 0:
                errors.append(f"SLA_DAYS: must be > 0")
        except ValueError:
            errors.append(f"SLA_DAYS: not an integer ({sla})")

    return errors


def main():
    env_path = sys.argv[1] if len(sys.argv) > 1 else ".env.prod"
    errors = validate(env_path)
    if errors:
        print(f"PREFLIGHT_FAIL ({env_path}):")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print(f"PREFLIGHT_OK ({env_path}): all required keys valid")


if __name__ == "__main__":
    main()
