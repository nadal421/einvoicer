import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "gap", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
from attestation import AttestationLock


def test_attestation_key_rotation_rejects_old_key():
    lock = AttestationLock(admin_key="key-v2")
    # Old key produces no token
    token_old = lock.attest("key-v1", "rel-1", "sha-a", "rv-1", 1000)
    assert token_old is None
    # New key produces a valid token
    token_new = lock.attest("key-v2", "rel-1", "sha-a", "rv-1", 1000)
    assert token_new is not None
    assert lock.verify(token_new, "rel-1", "sha-a", "rv-1", 1000) is True
    # Old key token (none) can't verify
    assert lock.verify(None, "rel-1", "sha-a", "rv-1", 1000) is False


def test_webhook_secret_rotation_rejects_old_sig():
    import hmac, hashlib, json
    from routes import create_paper_request, _verify_webhook_signature

    payload = json.dumps({"org":"a","address":"b","sku":"c"}, sort_keys=True)
    old_secret = "webhook-secret-v1"
    new_secret = "webhook-secret-v2"

    old_sig = hmac.new(old_secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    new_sig = hmac.new(new_secret.encode(), payload.encode(), hashlib.sha256).hexdigest()

    # With new_secret configured, old signature is rejected
    assert _verify_webhook_signature(payload, old_sig, new_secret) is False
    assert _verify_webhook_signature(payload, new_sig, new_secret) is True

    # create_paper_request with new_secret rejects old sig
    st, _ = create_paper_request({"org":"a","address":"b","sku":"c"}, secret=new_secret, sig=old_sig)
    assert st == 401
    st, _ = create_paper_request({"org":"a","address":"b","sku":"c"}, secret=new_secret, sig=new_sig)
    assert st == 201
