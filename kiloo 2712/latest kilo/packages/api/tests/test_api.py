import sys, os, json, hmac, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from routes import resolve_redirect, create_paper_request, export_csv, healthz, readyz

def test_redirect():
    st, loc = resolve_redirect("press-x", "SN1")
    assert st == 308 and "press-x" in loc

def test_redirect_bad():
    st, loc = resolve_redirect("../x")
    assert st == 400

def test_redirect_ssrf():
    st, loc = resolve_redirect("http://evil.com/x")
    assert st == 400

def test_rate_limit():
    limited=False
    for i in range(250):
        st, _ = resolve_redirect("press-x", client_ip="1.2.3.4")
        if st==429:
            limited=True
            break
    assert limited

def test_paper_request():
    st, body = create_paper_request({"org":"a","address":"b","sku":"c"})
    assert st == 201 and body["status"]=="OPEN"

def test_paper_idempotent_dup():
    seen=set()
    st1,_ = create_paper_request({"org":"a","address":"b","sku":"c"}, idempotency_key="k1", seen_keys=seen)
    st2,_ = create_paper_request({"org":"a","address":"b","sku":"c"}, idempotency_key="k1", seen_keys=seen)
    assert st1==201 and st2==409

def test_webhook_bad_sig():
    payload=json.dumps({"org":"a","address":"b","sku":"c"}, sort_keys=True)
    secret="s"; sig=hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    st,_ = create_paper_request({"org":"a","address":"b","sku":"c"}, secret=secret, sig=sig)
    assert st==201
    st,_ = create_paper_request({"org":"a","address":"b","sku":"c"}, secret=secret, sig="bad")
    assert st==401

def test_export():
    csv = export_csv([{"id":1,"slug":"s","status":"OPEN"}])
    assert "s" in csv

def test_healthz():
    assert healthz()[0]==200
def test_readyz():
    assert readyz()[0]==200
