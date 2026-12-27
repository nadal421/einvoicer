import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from routes import resolve_redirect, create_paper_request, export_csv

def test_redirect():
    st, loc = resolve_redirect("press-x", "SN1")
    assert st == 308 and "press-x" in loc

def test_redirect_bad():
    st, loc = resolve_redirect("../x")
    assert st == 400

def test_paper_request():
    st, body = create_paper_request({"org":"a","address":"b","sku":"c"})
    assert st == 201 and body["status"]=="OPEN"

def test_paper_missing():
    st, body = create_paper_request({"org":"a"})
    assert st == 400

def test_export():
    csv = export_csv([{"id":1,"slug":"s","status":"OPEN"}])
    assert "s" in csv
