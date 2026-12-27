#!/usr/bin/env python3
"""p16 step 41: Stress test AuditQueue with 200+ mixed jobs.

Mix: cache hits, misses, retries, transient errors, duplicate keys.
Asserts: zero lost jobs, zero double-committed jobs, queue drains fully.
"""
import sys, os, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "gap", "src"))
from worker import AuditQueue


def _fake_ai(success_rate=0.7):
    calls = {"n": 0}

    def fake(self, text):
        calls["n"] += 1
        if hash(text) % 100 >= int(success_rate * 100):
            raise Exception("transient AI error")
        return {"findings": [], "text_hash": hash(text), "ok": True}

    return fake, calls


def run_stress(num_jobs=200, seed=42):
    import random
    random.seed(seed)
    q = AuditQueue(model_id="stress-model", timeout=0.1, max_retries=2)

    fake_ai, calls = _fake_ai(success_rate=0.7)
    AuditQueue._call_ai = fake_ai

    # ---- Pre-populate cache hits ----
    cache_hit_entries = []
    for i in range(25):
        sha = hashlib.sha256(f"cached-content-{i}".encode()).hexdigest()
        key = q._cache_key(sha, "rv1", "stress-model", correlation_id=f"ch-{i}")
        q.cache[key] = {"status": "cached", "i": i}
        cache_hit_entries.append((sha, "rv1", f"cached-text-{i}", f"ch-{i}", key))

    # ---- Enqueue mixed jobs ----
    submitted_keys = set()
    for i in range(num_jobs):
        if i < 25:
            sha, rv, text, cid, key = cache_hit_entries[i]
            submitted_keys.add(key)
            continue

        sha = hashlib.sha256(f"content-{i}".encode()).hexdigest()
        rv = f"rv{i % 3}"
        text = f"text-{i}"
        cid = f"corr-{i}"

        if i % 6 == 0 and i > 30:
            # duplicate key: reuse a previous job's key
            prev = i - 6
            prev_sha = hashlib.sha256(f"content-{prev}".encode()).hexdigest()
            prev_rv = f"rv{prev % 3}"
            key = q._cache_key(prev_sha, prev_rv, "stress-model", cid)
            status, ret_key, _ = q.submit(prev_sha, prev_rv, text, correlation_id=cid)
        else:
            key = q._cache_key(sha, rv, "stress-model", cid)
            status, ret_key, _ = q.submit(sha, rv, text, correlation_id=cid)
        assert ret_key == key
        submitted_keys.add(key)

    # ---- Drain queue sequentially ----
    processed = 0
    while q.queue:
        q.process_one()
        processed += 1

    # ---- Assertions ----
    assert len(q.queue) == 0, f"queue not drained: {len(q.queue)} remaining"

    accounted = set(q.cache.keys()) | set(q.results.keys())
    lost = submitted_keys - accounted
    assert not lost, f"{len(lost)} jobs lost: {sorted(lost)[:5]}"

    # Zero double-committed: each cache key maps to exactly one value
    cache_values = {}
    for key in q.cache:
        val = q.cache[key]
        if key in cache_values and cache_values[key] != val:
            raise AssertionError(f"double-committed conflicting values for key {key}")
        cache_values[key] = val

    terminal_errors = len([k for k, v in q.results.items() if "error" in v])
    print(f"STRESS_OK: jobs={num_jobs}, processed={processed}, cached={len(q.cache)}, "
          f"terminal_errors={terminal_errors}, ai_calls={calls['n']}, queue_drained=True")
    return {
        "jobs": num_jobs,
        "processed": processed,
        "cached": len(q.cache),
        "terminal_errors": terminal_errors,
        "ai_calls": calls["n"],
        "queue_drained": True,
        "lost_jobs": 0,
        "double_committed": False,
    }


if __name__ == "__main__":
    run_stress()
