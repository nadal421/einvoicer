import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from engine import audit_document

def test_compliant():
    text = "Manual v2. Contact: support@example.com manufacturer address. EU 2023/1230."
    r = audit_document(text)
    assert isinstance(r["findings"], list)

def test_outdated():
    text = "This manual cites 2006/42/EC. manufacturer contact: a@b.com"
    r = audit_document(text)
    rules = [f["rule"] for f in r["findings"]]
    assert "legacy_directive" in rules

def test_missing_contact():
    text = "Manual cites 2023/1230 only. manufacturer no email"
    r = audit_document(text)
    rules = [f["rule"] for f in r["findings"]]
    assert "missing_digital_contact" in rules
