import os, json, hmac, hashlib, time, sys, importlib.util

# Load shared_py structured logging directly from file to avoid stdlib 'logging' collision
_logging_path = os.path.join(os.path.dirname(__file__), "..", "..", "shared_py", "src", "logging.py")
_spec = importlib.util.spec_from_file_location("vault_logging", _logging_path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
_slog = _mod.log

def _log(component, event, level="info", correlation_id=None, **fields):
    if _slog:
        _slog(component, event, level=level, correlation_id=correlation_id, **fields)


def _now_ts():
    return int(time.time())


class AttestationLock:
    def __init__(self, admin_key=None):
        self.admin_key = admin_key or os.environ.get("ADMIN_ATTESTATION_KEY")
        self._attestations = {}

    def attest(self, admin_key, release_id, artifact_sha256, rule_version, timestamp=None):
        """Bind a human sign-off to the exact (release_id, artifact_sha256, rule_version, timestamp) tuple.

        Returns an attestation token (HMAC-signed JSON). Replay across releases is prevented
        because the token is cryptographically bound to the full tuple.
        """
        if not self.admin_key:
            raise RuntimeError("ADMIN_ATTESTATION_KEY not configured")
        if not hmac.compare_digest(admin_key, self.admin_key):
            return None
        if timestamp is None:
            timestamp = _now_ts()
        payload = {
            "release_id": release_id,
            "artifact_sha256": artifact_sha256,
            "rule_version": rule_version,
            "timestamp": timestamp,
        }
        token = _sign(self.admin_key, payload)
        self._attestations[token] = payload
        _log("attestation", "attested", release_id=release_id, rule_version=rule_version, timestamp=timestamp)
        return token

    def verify(self, token, release_id, artifact_sha256, rule_version, timestamp=None):
        """Verify an attestation token matches the exact tuple.

        Rejects replay: token must match the same release_id, artifact_sha256, rule_version,
        and timestamp (if provided).
        """
        if not token:
            return False
        payload = self._attestations.get(token)
        if payload is None:
            return False
        if not _verify_sig(self.admin_key, token):
            return False
        if payload.get("release_id") != release_id:
            return False
        if payload.get("artifact_sha256") != artifact_sha256:
            return False
        if payload.get("rule_version") != rule_version:
            return False
        if timestamp is not None and payload.get("timestamp") != timestamp:
            return False
        return True

    def require_attested(self, release_text, token=None, release_id=None, artifact_sha256=None,
                         rule_version=None, timestamp=None):
        """Block publishing any release containing DRAFT remediation without a valid attestation.

        When DRAFT text is present, a valid attestation bound to the release tuple is required.
        """
        if "DRAFT - REQUIRES HUMAN SIGN-OFF" in release_text:
            if not self.verify(token, release_id, artifact_sha256, rule_version, timestamp):
                _log("attestation", "draft_blocked", level="warn", release_id=release_id, rule_version=rule_version)
                return False, "human sign-off required before publishing DRAFT remediation"
        return True, None


def _sign(secret, payload):
    canon = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    sig = hmac.new(secret.encode(), canon.encode(), hashlib.sha256).hexdigest()
    return json.dumps({"payload": payload, "sig": sig}, separators=(",", ":"))


def _verify_sig(secret, token):
    try:
        obj = json.loads(token)
        canon = json.dumps(obj["payload"], sort_keys=True, separators=(",", ":"))
        expected = hmac.new(secret.encode(), canon.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, obj["sig"])
    except Exception:
        return False
