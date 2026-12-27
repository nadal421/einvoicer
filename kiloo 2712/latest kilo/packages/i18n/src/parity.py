import re, sqlite3, json, os

def extract_numbers(text):
    return re.findall(r"\d+(?:\.\d+)?", text)

def check_parity(source, target):
    issues = []
    sn = extract_numbers(source)
    tn = extract_numbers(target)
    if sn != tn:
        issues.append({"type":"numeric_drift","source":sn,"target":tn})
    for warn in ["WARNING","CAUTION","DANGER"]:
        if warn in source.upper() and warn not in target.upper():
            issues.append({"type":"missing_safety_warning","label":warn})
    return issues

def country_languages(cc):
    mapping = {"DE":["de"],"FR":["fr"],"IT":["it"],"ES":["es"],"BE":["nl","fr"],"CH":["de","fr","it"]}
    return mapping.get(cc,["en"])

class TranslationMemory:
    def __init__(self, db_path=":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute("CREATE TABLE IF NOT EXISTS tm (id INTEGER PRIMARY KEY, seg TEXT, source_lang TEXT, target_lang TEXT, status TEXT DEFAULT 'PENDING')")
        self.conn.commit()
    def add(self, seg, sl, tl, status="PENDING"):
        self.conn.execute("INSERT INTO tm(seg,source_lang,target_lang,status) VALUES (?,?,?,?)",(seg,sl,tl,status))
        self.conn.commit()
