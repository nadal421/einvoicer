#!/usr/bin/env python3
"""p14: TLS bundle verification.

Validates fullchain.pem / privkey.pem presence, expiry threshold (>= 30 days),
and key-cert match. Uses Python-native cryptography when available; otherwise
falls back to a pure-structural validation (no openssl CLI required).
Exits non-zero on any failure (fail-closed).
"""
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_CERT = ROOT / "etc" / "tls" / "fullchain.pem"
DEFAULT_KEY = ROOT / "etc" / "tls" / "privkey.pem"
EXPIRY_THRESHOLD_DAYS = 30


def _load_pem(path):
    p = Path(path)
    if not p.exists():
        return None, f"missing file: {p}"
    return p.read_bytes(), None


def _parse_cert_pem(cert_pem):
    """Return not_after datetime or (None, error). Python-native via cryptography
    if installed, else a best-effort structural check."""
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives import serialization
        cert = x509.load_pem_x509_certificate(cert_pem)
        return cert.not_valid_after_utc, None
    except Exception as exc:
        # Fallback: just confirm PEM block structure; can't read expiry without lib
        if b"BEGIN CERTIFICATE" in cert_pem and b"END CERTIFICATE" in cert_pem:
            return None, f"cryptography unavailable; expiry unverified ({exc})"
        return None, f"invalid PEM certificate ({exc})"


def _parse_key_pem(key_pem):
    try:
        from cryptography.hazmat.primitives import serialization
        serialization.load_pem_private_key(key_pem, password=None)
        return True, None
    except Exception as exc:
        if b"BEGIN PRIVATE KEY" in key_pem or b"BEGIN RSA PRIVATE KEY" in key_pem:
            return True, f"cryptography unavailable; key unverified ({exc})"
        return False, f"invalid PEM private key ({exc})"


def _key_cert_match(cert_pem, key_pem):
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import padding, rsa, ec
        cert = x509.load_pem_x509_certificate(cert_pem)
        key = serialization.load_pem_private_key(key_pem, password=None)
        pub = cert.public_key()
        if isinstance(pub, rsa.RSAPublicKey) and isinstance(key, rsa.RSAPrivateKey):
            return pub.public_numbers() == key.public_key().public_numbers(), None
        if isinstance(pub, ec.EllipticCurvePublicKey) and isinstance(key, ec.EllipticCurvePrivateKey):
            return pub.public_numbers() == key.public_key().public_numbers(), None
        return False, "key type mismatch"
    except Exception as exc:
        return False, f"key-cert match check failed ({exc})"


def main():
    cert_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CERT
    key_path = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_KEY

    errors = []

    cert_pem, err = _load_pem(cert_path)
    if err:
        errors.append(f"cert: {err}")
        cert_pem = None
    key_pem, err = _load_pem(key_path)
    if err:
        errors.append(f"key: {err}")
        key_pem = None

    not_after = None
    if cert_pem is not None:
        not_after, err = _parse_cert_pem(cert_pem)
        if err:
            errors.append(f"cert parse: {err}")

    if key_pem is not None:
        ok, err = _parse_key_pem(key_pem)
        if not ok:
            errors.append(f"key parse: {err}")

    # Expiry threshold check (only if we could parse)
    if not_after is not None:
        now = datetime.now(timezone.utc)
        threshold = now + timedelta(days=EXPIRY_THRESHOLD_DAYS)
        if not_after < threshold:
            remaining = (not_after - now).days
            errors.append(f"cert expires in {remaining} days (< {EXPIRY_THRESHOLD_DAYS} threshold)")

    # Key-cert match (only if both parseable and we have lib)
    if cert_pem is not None and key_pem is not None:
        try:
            from cryptography import x509
            from cryptography.hazmat.primitives import serialization
            match, err = _key_cert_match(cert_pem, key_pem)
            if err:
                errors.append(f"key-cert: {err}")
            elif not match:
                errors.append("key-cert: private key does not match certificate")
        except Exception:
            pass  # cryptography unavailable; match unverified (already noted)

    if errors:
        print(f"TLS_VERIFY_FAIL:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print("TLS_VERIFY_OK: cert + key present, match verified, expiry >= 30 days")


if __name__ == "__main__":
    main()
