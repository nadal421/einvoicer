import re, hashlib, json, os, urllib.request

LOCAL_AI_URL = os.environ.get("LOCAL_AI_URL","http://127.0.0.1:1235/v1")

def sha256_text(s):
    return hashlib.sha256(s.encode()).hexdigest()

def deterministic_scan(text):
    findings = []
    if re.search(r"2006/42/EC", text):
        findings.append({"severity":"HIGH","rule":"legacy_directive","evidence":"2006/42/EC","page":1})
    if "manufacturer" not in text.lower() or "@" not in text:
        findings.append({"severity":"MED","rule":"missing_digital_contact","evidence":"","page":1})
    return findings

def get_model_id():
    try:
        data = json.loads(urllib.request.urlopen(f"{LOCAL_AI_URL}/models").read())
        return data["data"][0]["id"]
    except Exception:
        return None

def ai_audit(text, model_id):
    if not model_id:
        return []
    prompt = ("Return JSON array of findings with keys severity,rule,evidence,page. Text:\n" + text[:3000])
    payload = {"model": model_id, "messages":[{"role":"user","content":prompt}]}
    try:
        req = urllib.request.Request(f"{LOCAL_AI_URL}/chat/completions", data=json.dumps(payload).encode(), headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            content = json.loads(r.read())["choices"][0]["message"]["content"]
        content = content.strip()
        if content.startswith("```"):
            content = content.split("```",2)[1]
            if content.startswith("json"): content=content[4:]
            content=content.strip()
        return json.loads(content)
    except Exception:
        return []

def audit_document(text):
    model_id = get_model_id()
    det = deterministic_scan(text)
    ai = ai_audit(text, model_id)
    allf = det + (ai if isinstance(ai,list) else [])
    # ensure evidence substring
    verified = []
    for f in allf:
        ev = f.get("evidence","")
        if ev and ev not in text:
            continue
        verified.append(f)
    return {"findings": verified, "model_id": model_id, "draft_remediation": "DRAFT - REQUIRES QUALIFIED HUMAN SIGN-OFF"}
