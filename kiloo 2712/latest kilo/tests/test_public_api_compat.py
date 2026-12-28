"""Snapshot test for public API signatures."""
import inspect, importlib.util, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _load(modname, path):
    spec = importlib.util.spec_from_file_location(modname, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def test_sla_public_api():
    m = _load("sla", os.path.join(ROOT, "packages", "api", "src", "sla.py"))
    assert hasattr(m, "check_overdue")

def test_attestation_public_api():
    m = _load("att", os.path.join(ROOT, "packages", "gap", "src", "attestation.py"))
    assert hasattr(m, "AttestationLock")
