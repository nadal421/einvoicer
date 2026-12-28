#!/usr/bin/env python3
"""Profile hot paths in sla.py and attestation.py (Step 179)."""
import cProfile, pstats, io, sys, os, sqlite3, tempfile
sys.path.insert(0, "packages/api/src")
sys.path.insert(0, "packages/gap/src")
import sla, attestation

# Profile sla.check_overdue with large batch
fd, path = tempfile.mkstemp(suffix=".db")
os.close(fd)
conn = sqlite3.connect(path)
conn.row_factory = sqlite3.Row
conn.execute("CREATE TABLE paper_requests(id INTEGER PRIMARY KEY, machine_id INTEGER, locale TEXT, requested_at TEXT, status TEXT, paper_request_due_at TEXT)")
for i in range(10000):
    from datetime import datetime, timedelta, timezone
    requested = (datetime.now(timezone.utc) - timedelta(days=i % 35)).replace(tzinfo=None)
    due = requested + timedelta(days=30)
    conn.execute("INSERT INTO paper_requests(machine_id,locale,requested_at,status,paper_request_due_at) VALUES (1,'en',?,?,?)",
                 (requested.isoformat(), "OPEN", due.isoformat()))
conn.commit()

pr = cProfile.Profile()
pr.enable()
for _ in range(100):
    sla.check_overdue(conn)
pr.disable()
s = io.StringIO()
ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
ps.print_stats(10)
print("=== sla.check_overdue (10000 rows x 100 calls) ===")
print(s.getvalue())

# Profile attestation verify
lock = attestation.AttestationLock(admin_key="test-key")
token = lock.attest("test-key", "rel-1", "sha-a", "rv-1")
pr2 = cProfile.Profile()
pr2.enable()
for _ in range(10000):
    lock.verify(token, "rel-1", "sha-a", "rv-1")
pr2.disable()
s2 = io.StringIO()
ps2 = pstats.Stats(pr2, stream=s2).sort_stats("cumulative")
ps2.print_stats(10)
print("=== attestation.verify (10000 calls) ===")
print(s2.getvalue())

conn.close()
os.unlink(path)
print("PROFILING_DONE")
