import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from attestation import AttestationLock


def test_blocks_draft_when_not_attested():
    lock = AttestationLock(admin_key="secret")
    ok, msg = lock.require_attested("DRAFT - REQUIRES HUMAN SIGN-OFF: remediation text")
    assert ok is False
    assert "human sign-off" in msg


def test_allows_draft_when_attested():
    lock = AttestationLock(admin_key="secret")
    token = lock.attest("secret", "rel-1", "sha-a", "rv-1", 1000)
    assert token is not None
    ok, msg = lock.require_attested(
        "DRAFT - REQUIRES HUMAN SIGN-OFF: remediation text",
        token=token, release_id="rel-1", artifact_sha256="sha-a", rule_version="rv-1", timestamp=1000,
    )
    assert ok is True
    assert msg is None


def test_rejects_wrong_key():
    lock = AttestationLock(admin_key="secret")
    token = lock.attest("wrong", "rel-1", "sha-a", "rv-1", 1000)
    assert token is None


def test_allows_non_draft_without_attestation():
    lock = AttestationLock(admin_key="secret")
    ok, msg = lock.require_attested("Final approved remediation text")
    assert ok is True

def test_raises_when_no_admin_key_configured():
    os.environ.pop("ADMIN_ATTESTATION_KEY", None)
    lock = AttestationLock()
    try:
        lock.attest("anything", "rel-1", "sha-a", "rv-1", 1000)
        assert False
    except RuntimeError:
        pass
