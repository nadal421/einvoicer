import sys, os, tempfile, hashlib
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import preflight_env

VALID_ENV = {
    "TLS_CERT_PATH": "/etc/tls/fullchain.pem",
    "TLS_KEY_PATH": "/etc/tls/privkey.pem",
    "DATABASE_URL": "postgresql://vault:Str0ng!Pass@db:5432/vault",
    "DB_HOST": "db",
    "DB_PORT": "5432",
    "DB_USER": "vault",
    "DB_PASSWORD": "Str0ng!Pass",
    "DB_NAME": "vault",
    "WEBHOOK_SECRET": "Wh00k_S3cr3t_K3y!",
    "STRIPE_WEBHOOK_SECRET": "Str1p3_W3bh00k_S3cr3t!",
    "OBJECT_STORAGE_PROVIDER": "r2",
    "R2_ENDPOINT": "https://acme.r2.cloudflarestorage.com",
    "R2_ACCESS_KEY_ID": "ACCESS_KEY_12345",
    "R2_SECRET_ACCESS_KEY": "s3cr3t_R2_K3y_ABC123",
    "R2_BUCKET": "machinery-vault-worm",
    "LOCAL_AI_URL": "http://127.0.0.1:1235/v1",
    "APP_ENV": "production",
    "PORT": "8000",
    "ENCRYPTION_KEY": "0123456789ABCDEF0123456789ABCDEF",
    "SLA_DAYS": "30",
    "OVERDUE_ALERT_WEBHOOK": "https://hooks.example.com/alert",
    "ADMIN_ATTESTATION_KEY": "Adm1n_Att3st@t10n_K3y!",
}


def _write_env(content):
    fd, path = tempfile.mkstemp(suffix=".env")
    with os.fdopen(fd, "w") as f:
        f.write(content)
    return path


def test_valid_env_passes():
    path = _write_env("\n".join(f"{k}={v}" for k, v in VALID_ENV.items()))
    errors = preflight_env.validate(path)
    assert errors == [], errors
    os.remove(path)


def test_missing_key_fails():
    env = dict(VALID_ENV)
    del env["ENCRYPTION_KEY"]
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("ENCRYPTION_KEY" in e for e in errors), errors
    os.remove(path)


def test_placeholder_fails():
    env = dict(VALID_ENV)
    env["WEBHOOK_SECRET"] = "CHANGE_ME"
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("WEBHOOK_SECRET" in e and "placeholder" in e.lower() for e in errors), errors
    os.remove(path)


def test_empty_value_fails():
    env = dict(VALID_ENV)
    env["DB_PASSWORD"] = ""
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("DB_PASSWORD" in e for e in errors), errors
    os.remove(path)


def test_weak_encryption_key_fails():
    env = dict(VALID_ENV)
    env["ENCRYPTION_KEY"] = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("ENCRYPTION_KEY" in e for e in errors), errors
    os.remove(path)


def test_weak_webhook_secret_fails():
    env = dict(VALID_ENV)
    env["WEBHOOK_SECRET"] = "weak"
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("WEBHOOK_SECRET" in e for e in errors), errors
    os.remove(path)


def test_non_url_database_url_fails():
    env = dict(VALID_ENV)
    env["DATABASE_URL"] = "not-a-url"
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("DATABASE_URL" in e for e in errors), errors
    os.remove(path)


def test_bad_port_fails():
    env = dict(VALID_ENV)
    env["PORT"] = "not-a-port"
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("PORT" in e for e in errors), errors
    os.remove(path)


def test_r2_endpoint_placeholder_fails():
    env = dict(VALID_ENV)
    env["R2_ENDPOINT"] = "https://<account>.r2.cloudflarestorage.com"
    path = _write_env("\n".join(f"{k}={v}" for k, v in env.items()))
    errors = preflight_env.validate(path)
    assert any("R2_ENDPOINT" in e for e in errors), errors
    os.remove(path)


def test_file_not_found_returns_empty():
    errors = preflight_env.validate("/nonexistent/.env.prod")
    assert errors == []
