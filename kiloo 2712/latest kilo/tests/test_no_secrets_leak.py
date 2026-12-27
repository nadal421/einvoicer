import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "api", "src"))
from routes import create_paper_request, resolve_redirect


def test_error_responses_leak_no_secrets():
    # Missing field: error names the field but does not echo provided values
    st, body = create_paper_request({"org":"ACME Corp","address":"1 Main St"})
    assert st == 400
    assert "ACME Corp" not in str(body)
    assert "1 Main St" not in str(body)

    # Invalid webhook signature -> generic error, no secret echoed
    st, body = create_paper_request({"org":"a","address":"b","sku":"c"}, secret="supersecret", sig="bad")
    assert st == 401
    assert "supersecret" not in str(body)

    # SSRF guard -> generic error, no input echoed
    st, body = resolve_redirect("http://evil.com/secret")
    assert st == 400
    assert "evil" not in str(body)
    assert "secret" not in str(body)


def test_rate_limit_response_generic():
    st, body = resolve_redirect("press-x", client_ip="1.2.3.4")
    assert st == 308
    assert "1.2.3.4" not in str(body)
