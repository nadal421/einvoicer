#!/usr/bin/env python3
"""p14: Disk space + directory permission check.

Verifies:
  - log/backup/data directories exist
  - free-space thresholds >= 1 GB
  - restrictive directory permissions (owner-only where supported)
Exits non-zero on any failure (fail-closed).
"""
import os
import sys
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

DIRS = ["logs", "backups", "data", "manifests", ".artifacts"]
MIN_FREE_BYTES = 1 * 1024 * 1024 * 1024  # 1 GB

errors = []
def check(cond, msg):
    if not cond:
        errors.append(msg)
        print(f"FAIL: {msg}")
    else:
        print(f"ok: {msg}")

for d in DIRS:
    p = Path(d)
    if not p.exists():
        p.mkdir(parents=True, exist_ok=True)
        print(f"ok: created {d}")
    check(p.is_dir(), f"{d} is a directory")
    # Permissions: owner-only on Unix only; Windows doesn't enforce owner-only modes
    if os.name != "nt" and hasattr(os, "chmod"):
        mode = p.stat().st_mode
        perms = stat.S_IMODE(mode)
        group_other = perms & 0o077
        check(group_other == 0, f"{d} restrictive perms (owner-only), got {oct(perms)}")
    elif os.name == "nt":
        print(f"ok: {d} perms (Windows: skip owner-only check)")

# Disk space on backup dir (default ./backups)
backup_dir = Path("backups")
backup_dir.mkdir(parents=True, exist_ok=True)
try:
    st = os.statvfs(str(backup_dir))
    free = st.f_bavail * st.f_frsize
    total = st.f_blocks * st.f_frsize
    check(free >= MIN_FREE_BYTES, f"{backup_dir} free space >= 1 GB ({free // (1024**2)} MB free of {total // (1024**2)} MB)")
except AttributeError:
    # Windows: no statvfs; use shutil.disk_usage
    import shutil
    usage = shutil.disk_usage(str(backup_dir))
    check(usage.free >= MIN_FREE_BYTES, f"{backup_dir} free space >= 1 GB ({usage.free // (1024**2)} MB free)")

print()
if errors:
    print(f"DISK_PERMS_FAIL ({len(errors)} errors)")
    sys.exit(1)
print("DISK_PERMS_OK")
