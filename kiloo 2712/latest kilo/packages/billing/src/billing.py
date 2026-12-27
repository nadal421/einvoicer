import csv, io, hmac, hashlib

PLANS = {"migration":None,"starter":29,"growth":79}

def has_entitlement(plan, feature):
    if plan == "growth": return True
    if plan == "starter": return feature in ("vault","qr")
    return feature == "migration_pack"

def verify_webhook(payload, sig, secret):
    mac = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(mac, sig)

def import_leads(csv_text):
    reader = csv.DictReader(io.StringIO(csv_text))
    leads = []
    seen = set()
    for row in reader:
        if not row.get("company"): continue
        key = (row.get("company"), row.get("country"))
        if key in seen: continue
        seen.add(key)
        leads.append(row)
    return leads
