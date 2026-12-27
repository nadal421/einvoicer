import json, time, hashlib, urllib.request, os, threading, sqlite3
from collections import deque

LOCAL_AI_URL = os.environ.get("LOCAL_AI_URL", "http://127.0.0.1:1235/v1")


class AuditQueue:
    def __init__(self, model_id=None, timeout=60, max_retries=3, db_path=None):
        self.model_id = model_id
        self.timeout = timeout
        self.max_retries = max_retries
        self.cache = {}
        self.queue = deque()
        self.results = {}
        self.lock = threading.Lock()
        self.db_path = db_path

    def _cache_key(self, content_sha256, rule_version, model_id, correlation_id=None):
        base = f"{content_sha256}:{rule_version}:{model_id}"
        if correlation_id:
            base += f":{correlation_id}"
        return hashlib.sha256(base.encode()).hexdigest()

    def submit(self, content_sha256, rule_version, text, correlation_id=None):
        key = self._cache_key(content_sha256, rule_version, self.model_id, correlation_id)
        with self.lock:
            if key in self.cache:
                return ("cached", self.cache[key], correlation_id)
            job = {"key": key, "text": text, "attempts": 0,
                   "correlation_id": correlation_id}
            self.queue.append(job)
            return ("queued", key, correlation_id)

    def _call_ai(self, text):
        prompt = ("Return JSON array of findings with keys severity,rule,evidence,page. Text:\n" + text[:3000])
        payload = {"model": self.model_id, "messages":[{"role":"user","content":prompt}]}
        body = json.dumps(payload).encode()
        last = None
        for attempt in range(self.max_retries):
            try:
                req = urllib.request.Request(f"{LOCAL_AI_URL}/chat/completions", data=body, headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    content = json.loads(r.read())["choices"][0]["message"]["content"]
                content = content.strip()
                if content.startswith("```"):
                    content = content.split("```",2)[1]
                    if content.startswith("json"): content=content[4:]
                content=content.strip()
                return json.loads(content)
            except Exception as e:
                last = e
                time.sleep(2 ** attempt)
        raise last

    def process_one(self):
        with self.lock:
            if not self.queue:
                return None
            job = self.queue.popleft()
        job["attempts"] += 1
        try:
            result = self._call_ai(job["text"])
            with self.lock:
                self.cache[job["key"]] = result
                self.results[job["key"]] = result
            # record audit event with correlation_id
            if self.db_path:
                self._record_audit("audit_run", {
                    "cache_key": job["key"],
                    "correlation_id": job.get("correlation_id"),
                    "model_id": self.model_id,
                })
            return result
        except (KeyboardInterrupt, SystemExit):
            # Graceful shutdown: requeue in-flight job at front, no partial commit
            with self.lock:
                self.queue.appendleft(job)
            raise
        except Exception:
            with self.lock:
                if job["attempts"] < self.max_retries:
                    self.queue.append(job)
                self.results[job["key"]] = {"error": str(job.get("last_error","failed"))}
            return None

    def _record_audit(self, event_type, payload):
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute("INSERT INTO audit_events(event_type,payload) VALUES (?,?)",
                         (event_type, json.dumps(payload, sort_keys=True)))
            conn.commit()
            conn.close()
        except Exception:
            pass
