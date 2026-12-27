import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from attestation import AttestationLock


def _make_lock(admin_key="admin-secret"):
    return AttestationLock(admin_key=admin_key)


def test_attestation_binds_to_full_tuple():
    lock = _make_lock()
    token = lock.attest(
        admin_key="admin-secret",
        release_id="rel-1",
        artifact_sha256="sha-a",
        rule_version="rv-1",
        timestamp=1000,
    )
    assert token is not None
    assert lock.verify(token, "rel-1", "sha-a", "rv-1", 1000) is True


def test_replay_different_release_id_rejected():
    lock = _make_lock()
    token = lock.attest("admin-secret", "rel-1", "sha-a", "rv-1", 1000)
    assert lock.verify(token, "rel-2", "sha-a", "rv-1", 1000) is False


def test_replay_different_artifact_sha256_rejected():
    lock = _make_lock()
    token = lock.attest("admin-secret", "rel-1", "sha-a", "rv-1", 1000)
    assert lock.verify(token, "rel-1", "sha-b", "rv-1", 1000) is False


def test_replay_different_rule_version_rejected():
    lock = _make_lock()
    token = lock.attest("admin-secret", "rel-1", "sha-a", "rv-1", 1000)
    assert lock.verify(token, "rel-1", "sha-a", "rv-2", 1000) is False


def test_replay_different_timestamp_rejected():
    lock = _make_lock()
    token = lock.attest("admin-secret", "rel-1", "sha-a", "rv-1", 1000)
    assert lock.verify(token, "rel-1", "sha-a", "rv-1", 2000) is False


def test_wrong_admin_key_rejected():
    lock = _make_lock(admin_key="correct")
    token = lock.attest("wrong-key", "rel-1", "sha-a", "rv-1", 1000)
    assert token is None


def test_unknown_token_rejected():
    lock = _make_lock()
    assert lock.verify("garbage-token", "rel-1", "sha-a", "rv-1", 1000) is False


def test_draft_blocked_without_attestation():
    lock = _make_lock()
    ok, msg = lock.require_attested(
        "DRAFT - REQUIRES HUMAN SIGN-OFF: remediate",
        token=None, release_id="rel-1", artifact_sha256="sha-a", rule_version="rv-1", timestamp=1000,
    )
    assert ok is False
    assert "human sign-off" in msg


def test_draft_allowed_with_valid_attestation():
    lock = _make_lock()
    token = lock.attest("admin-secret", "rel-1", "sha-a", "rv-1", 1000)
    ok, msg = lock.require_attested(
        "DRAFT - REQUIRES HUMAN SIGN-OFF: remediate",
        token=token, release_id="rel-1", artifact_sha256="sha-a", rule_version="rv-1", timestamp=1000,
    )
    assert ok is True
    assert msg is None


def test_draft_blocked_with_attestation_wrong_release():
    lock = _make_lock()
    token = lock.attest("admin-secret", "rel-1", "sha-a", "rv-1", 1000)
    ok, msg = lock.require_attested(
        "DRAFT - REQUIRES HUMAN SIGN-OFF: remediate",
        token=token, release_id="rel-2", artifact_sha256="sha-a", rule_version="rv-1", timestamp=1000,
    )
    assert ok is False


def test_non_draft_allowed_without_attestation():
    lock = _make_lock()
    ok, msg = lock.require_attested("Final approved remediation text")
    assert ok is True
    assert msg is None


def test_raises_when_no_admin_key_configured():
    os.environ.pop("ADMIN_ATTESTATION_KEY", None)
    lock = AttestationLock()
    try:
        lock.attest("anything", "rel-1", "sha-a", "rv-1", 1000)
        assert False
    except RuntimeError:
        pass
