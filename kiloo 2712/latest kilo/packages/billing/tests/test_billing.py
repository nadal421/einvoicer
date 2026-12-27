import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from billing import has_entitlement, verify_webhook, import_leads

def test_entitlement():
    assert has_entitlement("growth","diff") is True
    assert has_entitlement("starter","diff") is False

def test_webhook():
    import hmac, hashlib
    payload="{}"; secret="s"
    sig=hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    assert verify_webhook(payload, sig, secret)
    assert not verify_webhook(payload, "bad", secret)

def test_import():
    csv="company,country\nAcme,DE\nAcme,DE\n,BE\n"
    leads=import_leads(csv)
    assert len(leads)==1
