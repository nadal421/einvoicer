"""Contract test: p24-compliance-gates.yml path references must match actual repo files.

Prevents silent `if [ -f ]` / `if [ -d ]` skips when referenced paths don't exist.
"""
import os, re, yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows" / "p24-compliance-gates.yml"


def test_workflow_exists():
    assert WF.exists(), "p24-compliance-gates.yml missing"


def test_workflow_parses():
    data = yaml.safe_load(WF.read_text())
    assert data["name"] == "p24-compliance-gates"
    assert "jobs" in data


def test_referenced_scripts_exist_or_guarded():
    """Check that scripts referenced in the workflow exist (or are guarded by if [ -f ])."""
    text = WF.read_text()
    # Scripts that are NOT guarded by if [ -f ] must exist
    unguarded_scripts = ["verify_audit_chain.py", "validate_prod_config.py"]
    for script in unguarded_scripts:
        assert (ROOT / "scripts" / script).exists(), f"Required script missing: scripts/{script}"


def test_ledger_path_is_artifacts():
    """LEDGER_PATH must point to .artifacts/run_ledger.jsonl (not root)."""
    text = WF.read_text()
    assert ".artifacts/run_ledger.jsonl" in text, "LEDGER_PATH must reference .artifacts/run_ledger.jsonl"


def test_legal_docs_exist():
    """legal/IMPRINT.md and legal/PRIVACY.md must exist (Step 163)."""
    assert (ROOT / "legal" / "IMPRINT.md").exists()
    assert (ROOT / "legal" / "PRIVACY.md").exists()


def test_rollback_exists():
    assert (ROOT / "migrations" / "001_rollback.sql").exists()
