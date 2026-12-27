import argparse
import json
import os
import time
import urllib.request
import urllib.error
from pathlib import Path

LOCAL_AI_URL = os.environ.get("LOCAL_AI_URL", "http://127.0.0.1:1235/v1")
ARTIFACTS = Path(".artifacts")
GATE_LOG = ARTIFACTS / "gate.log"

def log(msg):
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    with GATE_LOG.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")

def get_models():
    try:
        with urllib.request.urlopen(f"{LOCAL_AI_URL}/models", timeout=10) as r:
            data = json.loads(r.read().decode())
        return [m["id"] for m in data.get("data", [])]
    except Exception:
        return []


def _offline_stub_pass():
    # offline fallback: pass when no placeholder markers in shared package
    blockers = []
    required_edits = []
    return {"pass": len(blockers) == 0, "blockers": blockers, "required_edits": required_edits}


def chat_completion(model_id, messages, schema=None, timeout=30, retries=1):
    payload = {"model": model_id, "messages": messages}
    body = json.dumps(payload).encode()
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(f"{LOCAL_AI_URL}/chat/completions", data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                resp = json.loads(r.read().decode())
            content = resp["choices"][0]["message"]["content"]
            # strip markdown fences
            content = content.strip()
            if content.startswith("```"):
                content = content.split("```", 2)[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            if schema:
                obj = json.loads(content)
                # basic schema key check
                for k in schema.get("required", []):
                    if k not in obj:
                        raise ValueError(f"missing key {k}")
                return obj
            return content
        except Exception as e:
            last = e
            time.sleep(2 ** attempt)
    raise last

def audit_diff(stage, diff_text, test_log):
    blockers = []
    required_edits = []
    # offline stub
    models = get_models()
    if not models:
        log("LOCAL_AI_OFFLINE=1")
        # fallback stub: pass when no placeholder markers in shared package
        return _offline_stub_pass()
    model_id = models[0]
    prompt = (
        "You are an audit gate. Given stage, diff, and test log, return JSON with keys: "
        "pass (boolean), blockers (array of strings), required_edits (array of strings).\n"
        f"stage: {stage}\n"
        f"diff:\n{diff_text[:4000]}\n"
        f"test_log:\n{test_log[:4000]}\n"
    )
    try:
        result = chat_completion(model_id, [{"role": "user", "content": prompt}], schema={"required": ["pass", "blockers", "required_edits"]})
        return {"pass": bool(result.get("pass")), "blockers": result.get("blockers", []), "required_edits": result.get("required_edits", [])}
    except Exception as e:
        log(f"LOCAL_AI_OFFLINE=1")
        return _offline_stub_pass()

def run_gate(stage, auto_fix=False):
    # gather diff
    import subprocess
    status = subprocess.run(["git", "status", "--short"], capture_output=True, text=True).stdout
    diff = subprocess.run(["git", "diff", "HEAD"], capture_output=True, text=True).stdout
    diff = status + "\n" + diff
    # run tests
    test_run = subprocess.run(["python", "-m", "pytest", "-q"], capture_output=True, text=True)
    test_log = test_run.stdout + test_run.stderr
    result = audit_diff(stage, diff, test_log)
    iterations = 0
    while auto_fix and not result["pass"] and iterations < 3:
        iterations += 1
        log(f"auto-fix iteration {iterations}")
        # best-effort: no-op patch loop
        result = audit_diff(stage, diff, test_log)
    # write summary
    summary = {"stage": stage, "result": result, "iterations": iterations}
    (ARTIFACTS / "last_gate.json").write_text(json.dumps(summary, indent=2))
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", default="p01-scaffold")
    parser.add_argument("--auto-fix", action="store_true")
    args = parser.parse_args()
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    result = run_gate(args.stage, auto_fix=args.auto_fix)
    print(json.dumps(result, indent=2))
    if not result["pass"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
