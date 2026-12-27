import sys, os, hashlib, threading
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "gap", "src"))
from worker import AuditQueue


def make_q(model_id="m", timeout=0.1, max_retries=2):
    return AuditQueue(model_id=model_id, timeout=timeout, max_retries=max_retries)


# ---- Step 42: Cache key collision safety ----

def test_cache_key_differs_by_rule_version_and_model():
    q1 = make_q("m1")
    q2 = make_q("m2")
    k_rv1 = q1._cache_key("sha", "rv1", "m1")
    k_rv2 = q1._cache_key("sha", "rv2", "m1")
    k_m2 = q2._cache_key("sha", "rv1", "m2")
    assert k_rv1 != k_rv2, "rule_version must change cache key"
    assert k_rv1 != k_m2, "model_id must change cache key"
    assert k_rv2 != k_m2


def test_cache_key_includes_correlation_id():
    q = make_q("m1")
    k1 = q._cache_key("sha", "rv1", "m1", correlation_id="a")
    k2 = q._cache_key("sha", "rv1", "m1", correlation_id="b")
    assert k1 != k2, "correlation_id must change cache key"


def test_concurrent_submit_no_key_collision():
    q = make_q("m1")
    results = {}
    lock = threading.Lock()
    errors = []

    def worker(i):
        try:
            sha = hashlib.sha256(f"content-{i % 50}".encode()).hexdigest()
            rv = f"rv{i % 3}"
            status, key, _ = q.submit(sha, rv, f"text-{i}", correlation_id=f"cid-{i}")
            with lock:
                if key in results and results[key] != (sha, rv):
                    errors.append(f"key collision: {key} mapped to {(sha,rv)} and {results[key]}")
                results[key] = (sha, rv)
        except Exception as e:
            errors.append(str(e))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(200)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors, errors[:5]


# ---- Step 43: Dead-letter / max-retry ----

def test_max_retries_terminal_error_no_block():
    q = make_q("m1", max_retries=1)
    AuditQueue._call_ai = lambda self, text: (_ for _ in ()).throw(Exception("permanent failure"))

    status, key, _ = q.submit("sha", "rv", "text")
    assert status == "queued"
    # attempts=1, not < 1 -> terminal error, not requeued
    assert q.process_one() is None
    assert len(q.queue) == 0, "queue must not be blocked by dead-letter job"
    assert "error" in q.results[key], "job must be in terminal error state"


def test_retries_then_dead_letter():
    q = make_q("m1", max_retries=2)
    call_count = {"n": 0}

    def fail_twice(self, text):
        call_count["n"] += 1
        if call_count["n"] <= 2:
            raise Exception("transient")
        return {"ok": True}

    AuditQueue._call_ai = fail_twice
    status, key, _ = q.submit("sha", "rv", "text")
    # process_one #1: attempts=1, call #1 fails, requeued (1 < 2)
    assert q.process_one() is None
    assert len(q.queue) == 1
    # process_one #2: attempts=2, call #2 fails, NOT requeued (2 not < 2) -> dead letter
    assert q.process_one() is None
    assert len(q.queue) == 0
    assert "error" in q.results[key]


def test_dead_letter_does_not_block_other_jobs():
    q = make_q("m1", max_retries=1)

    def mixed(self, text):
        if "fail" in text:
            raise Exception("fail")
        return {"ok": True}

    AuditQueue._call_ai = mixed
    _, key_fail, _ = q.submit("sha-fail", "rv", "text-fail")
    _, key_ok, _ = q.submit("sha-ok", "rv", "text-ok")

    # Failing job -> dead letter, not requeued
    assert q.process_one() is None
    assert len(q.queue) == 1  # OK job still there
    assert "error" in q.results[key_fail]

    # OK job -> succeeds
    result = q.process_one()
    assert result is not None
    assert result["ok"] is True
    assert len(q.queue) == 0


# ---- Step 44: Graceful shutdown ----

def test_inflight_job_requeues_on_shutdown():
    """KeyboardInterrupt during _call_ai requeues the in-flight job, no partial commit."""
    q = make_q("m1", max_retries=3)
    interrupted = {"flag": False}

    def interrupt_ai(self, text):
        if interrupted["flag"]:
            raise KeyboardInterrupt("shutdown")
        return {"ok": True}

    AuditQueue._call_ai = interrupt_ai
    status, key, _ = q.submit("sha", "rv", "text")
    assert status == "queued"

    # Normal process succeeds
    result = q.process_one()
    assert result is not None
    assert result["ok"] is True
    assert key in q.cache
    assert len(q.queue) == 0

    # Now interrupt during next job
    _, key2, _ = q.submit("sha2", "rv", "text2")
    interrupted["flag"] = True
    try:
        q.process_one()
    except KeyboardInterrupt:
        pass
    # Job requeued (not lost), no partial cache/results commit
    assert len(q.queue) == 1, "job must be requeued after interrupted shutdown"
    assert key2 not in q.cache, "no partial cache commit on shutdown"
    assert key2 not in q.results, "no partial result on shutdown"
