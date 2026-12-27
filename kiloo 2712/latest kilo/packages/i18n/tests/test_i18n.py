import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from parity import check_parity, country_languages, TranslationMemory

def test_numeric_drift():
    issues = check_parity("Voltage 230V max 500kg", "Voltage 400V max 250kg")
    assert any(i["type"]=="numeric_drift" for i in issues)

def test_safety_warning():
    issues = check_parity("WARNING: do not operate", "Operate carefully")
    assert any(i["type"]=="missing_safety_warning" for i in issues)

def test_country():
    assert "fr" in country_languages("BE")

def test_tm():
    tm = TranslationMemory()
    tm.add("hello","en","de")
    assert tm.conn.execute("SELECT COUNT(*) FROM tm").fetchone()[0]==1
