import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import local_gate

def test_parse_audit_payload():
    r = local_gate.audit_diff("p01", "diff text", "tests ok")
    assert "pass" in r and "blockers" in r and "required_edits" in r
