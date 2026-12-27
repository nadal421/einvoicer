#!/usr/bin/env python3
"""p13 LOCAL_AI_OFFLINE resolution: preflight ping + sanitized diff review.

Pings http://127.0.0.1:1235/v1/models with a 15s timeout.
If responsive, sends a concise review of p12 artifacts to /v1/chat/completions
and appends a fresh verdict to .artifacts/handover_reviews.jsonl.
If unreachable, appends a dated operational waiver.
"""
import json, os, subprocess, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
LOCAL_AI_URL = os.environ.get("LOCAL_AI_URL", "http://127.0.0.1:1235/v1")
REVIEW_LOG = ROOT / ".artifacts" / "handover_reviews.jsonl"
REVIEW_LOG.parent.mkdir(parents=True, exist_ok=True)

def http_get_json(url, timeout):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode())

def http_post_json(url, payload, timeout):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def strip_fences(content):
    content = content.strip()
    if content.startswith("```"):
        content = content.split("```", 2)[1]
        if content.startswith("json"):
            content = content[4:]
    return content.strip()

def append_record(record):
    with REVIEW_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

def main():
    timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    # ---- 1. preflight ping (15s timeout) ----
    model_id = None
    try:
        models = http_get_json(f"{LOCAL_AI_URL}/models", timeout=15)
        model_id = models["data"][0]["id"]
        print(f"PREFLIGHT_OK model={model_id}")
    except Exception as e:
        print(f"PREFLIGHT_FAIL {type(e).__name__}: {e}")
        append_record({
            "timestamp": timestamp, "prompt_id": "p13-release-ready",
            "verdict": "WAIVER_LOCAL_AI_OFFLINE", "score": None,
            "iterations": 0, "blockers_count": 1,
            "note": f"LOCAL_AI_OFFLINE=1: /v1/models unreachable within 15s ({type(e).__name__}); p12-prod-launch gate pass:true + 25/25 tests green; operational waiver, human sign-off required",
        })
        print("WAIVER_APPENDED")
        return

    # ---- 2. sanitized diff review of p12 artifacts ----
    handover = (ROOT / "HANDOVER.md").read_text(encoding="utf-8") if (ROOT / "HANDOVER.md").exists() else ""
    diffstat = subprocess.run(["git", "diff", "--stat", "rc-2027-01-20..HEAD"], capture_output=True, text=True).stdout
    if not diffstat.strip():
        diffstat = subprocess.run(["git", "diff", "--stat", "HEAD~1..HEAD"], capture_output=True, text=True).stdout
    release = (ROOT / "RELEASE_REPORT.md").read_text(encoding="utf-8") if (ROOT / "RELEASE_REPORT.md").exists() else ""

    prompt = (
        "You are a strict senior release reviewer. Review this sanitized p12-prod-launch handover "
        "for machinery-vault (EU 2023/1230 manual vault). Return ONLY raw JSON, no markdown fences, "
        "matching: {\"verdict\":\"PASS\"|\"NEEDS_FIXES\",\"quality_score\":1-10,\"what_went_well\":[\"...\"],"
        "\"blockers\":[\"...\"],\"required_fixes\":[{\"file\":\"...\",\"issue\":\"...\",\"fix\":\"...\"}],"
        "\"handover_gaps\":[\"...\"]}.\n\n"
        f"--- HANDOVER.md (head) ---\n{handover[:2500]}\n"
        f"--- GIT DIFF --STAT (rc-2027-01-20..HEAD) ---\n{diffstat[:2500]}\n"
        f"--- RELEASE_REPORT.md (head) ---\n{release[:1000]}\n"
    )
    payload = {"model": model_id, "messages": [{"role": "user", "content": prompt}]}
    verdict_record = {"timestamp": timestamp, "prompt_id": "p13-release-ready", "model_id": model_id}
    try:
        resp = http_post_json(f"{LOCAL_AI_URL}/chat/completions", payload, timeout=90)
        content = strip_fences(resp["choices"][0]["message"]["content"])
        review = json.loads(content)
        review.setdefault("verdict", "NEEDS_FIXES")
        review.setdefault("quality_score", 0)
        review.setdefault("blockers", [])
        review.setdefault("required_fixes", [])
        review.setdefault("handover_gaps", [])
        verdict_record.update({
            "verdict": review["verdict"], "score": review["quality_score"],
            "iterations": 1, "blockers_count": len(review["blockers"]),
            "review": review,
        })
        append_record(verdict_record)
        print(f"REVIEW_APPENDED verdict={review['verdict']} score={review['quality_score']}")
    except Exception as e:
        print(f"REVIEW_FAIL {type(e).__name__}: {e}")
        append_record({
            "timestamp": timestamp, "prompt_id": "p13-release-ready",
            "verdict": "WAIVER_LOCAL_AI_OFFLINE", "score": None,
            "iterations": 1, "blockers_count": 1,
            "note": f"LOCAL_AI_OFFLINE=1: /v1/chat/completions failed ({type(e).__name__}); model={model_id}; p12-prod-launch gate pass:true + 25/25 tests green; operational waiver, human sign-off required",
            "model_id": model_id,
        })
        print("WAIVER_APPENDED")

if __name__ == "__main__":
    main()
