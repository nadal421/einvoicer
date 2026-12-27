#!/usr/bin/env python3
"""p16 step 52: Latency smoke benchmark for healthz, readyz, QR 308 routes.

Records p50/p95 response times into .artifacts/perf_p16.json.
"""
import sys, os, json, time, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, os.path.join(ROOT, "packages", "api", "src"))
from routes import healthz, readyz, resolve_redirect

OUT = ROOT / ".artifacts" / "perf_p16.json"
N = 1000


def percentile(sorted_vals, p):
    k = (len(sorted_vals) - 1) * (p / 100)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    d = k - f
    return sorted_vals[f] * (1 - d) + sorted_vals[c] * d


def bench(fn, *args, n=N):
    times = []
    # warmup
    for _ in range(10):
        fn(*args)
    for _ in range(n):
        t0 = time.perf_counter()
        fn(*args)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1_000_000)  # microseconds
    times.sort()
    return {
        "n": n,
        "min_us": round(times[0], 2),
        "max_us": round(times[-1], 2),
        "p50_us": round(percentile(times, 50), 2),
        "p95_us": round(percentile(times, 95), 2),
        "p99_us": round(percentile(times, 99), 2),
        "mean_us": round(statistics.mean(times), 2),
    }


def main():
    results = {
        "benchmark": "p16-latency-smoke",
        "iterations": N,
        "routes": {
            "GET /healthz": bench(healthz),
            "GET /readyz": bench(readyz),
            "GET /qr/:slug (308)": bench(resolve_redirect, "press-x", "SN1"),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"PERF_OK: {OUT}")
    for route, r in results["routes"].items():
        print(f"  {route}: p50={r['p50_us']}us p95={r['p95_us']}us p99={r['p99_us']}us")
    return 0


if __name__ == "__main__":
    sys.exit(main())
