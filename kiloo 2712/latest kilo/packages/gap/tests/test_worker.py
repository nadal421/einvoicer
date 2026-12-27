import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from worker import AuditQueue

def make_q(model_id="test-model"):
    return AuditQueue(model_id=model_id, timeout=1, max_retries=2)

def test_cache_hit_returns_cached():
    q = make_q("m1")
    key = q._cache_key("sha1", "rv1", "m1")
    q.cache[key] = {"rule": "x"}
    status, value = q.submit("sha1", "rv1", "text")
    assert status == "cached"
    assert value == {"rule": "x"}

def test_cache_key_changes_with_rule_version():
    q = make_q("m1")
    s1, k1 = q.submit("sha1", "rv1", "text")
    s2, k2 = q.submit("sha1", "rv2", "text")
    assert k1 != k2, "different rule_version must invalidate cache"

def test_cache_key_changes_with_model():
    q1 = make_q("m1")
    q2 = make_q("m2")
    s1, k1 = q1.submit("sha1", "rv1", "text")
    s2, k2 = q2.submit("sha1", "rv1", "text")
    assert k1 != k2

def test_idempotent_retry_requeues_then_errors():
    q = make_q("m1")
    status, key = q.submit("sha1", "rv1", "text")
    assert status == "queued"
    # max_retries=2: first failure requeues (attempts=1 < 2)
    assert q.process_one() is None
    assert len(q.queue) == 1
    # second failure reaches max_retries (attempts=2, not < 2) -> error, not requeued
    assert q.process_one() is None
    assert len(q.queue) == 0
    assert "error" in q.results[key]

def test_empty_queue_returns_none():
    q = make_q("m1")
    assert q.process_one() is None
