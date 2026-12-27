#!/usr/bin/env python3
"""p14: Repo secret scan.

Scans the repository for accidentally committed secrets:
  - .env files (except .env.prod.example template)
  - private key blocks (BEGIN PRIVATE KEY / BEGIN RSA PRIVATE KEY / BEGIN EC PRIVATE KEY)
  - hardcoded secrets tokens (sk_live, pk_live, ghp_, etc.)
  - placeholder values (CHANGE_ME) outside .env.prod.example
  - hardcoded http(s) URLs with embedded credentials (user:pass@)
Exits non-zero if any findings.
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORE_DIRS = {".git", "__pycache__", "node_modules", ".artifacts"}
IGNORE_FILES = {".env.prod.example"}

SECRET_PATTERNS = [
    (re.compile(r"sk_live_[A-Za-z0-9]{24,}"), "Stripe live secret key"),
    (re.compile(r"pk_live_[A-Za-z0-9]{24,}"), "Stripe live public key"),
    (re.compile(r"ghp_[A-Za-z0-9]{36,}"), "GitHub personal access token"),
    (re.compile(r"glpat-[A-Za-z0-9\-]{20,}"), "GitLab personal access token"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key ID"),
    (re.compile(r"[rR][eE][lL][eE][aA][sS][eE]\s*[:=]\s*['\"]?[A-Za-z0-9+/=]{20,}"), "possible release token"),
    (re.compile(r"BEGIN (RSA |EC |)PRIVATE KEY-----"), "private key block"),
    (re.compile(r"https?://[^:@\s]+:[^:@\s]+@"), "URL with embedded credentials"),
]

PLACEHOLDER_RE = re.compile(r"CHANGE_ME|<account>|CHANGE_ME_32_BYTE_KEY")

errors = []
CONFIG_EXTS = {".env", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".json"}

def check_file(path):
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return
    for line_no, line in enumerate(text.splitlines(), 1):
        for pat, label in SECRET_PATTERNS:
            if pat.search(line):
                errors.append(f"{path}:{line_no}: {label}")
        # CHANGE_ME placeholder only in config files (not code/docs templates)
        if path.suffix.lower() in CONFIG_EXTS and path.name != ".env.prod.example":
            if PLACEHOLDER_RE.search(line):
                errors.append(f"{path}:{line_no}: placeholder value")
    # .env files (not the example template)
    if path.name == ".env" and path.name not in IGNORE_FILES:
        errors.append(f"{path}: .env file committed")

def main():
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fn in files:
            p = Path(root) / fn
            if p.suffix in {".py", ".md", ".yml", ".yaml", ".json", ".toml", ".cfg", ".ini", ".env", ".sh", ".ts", ".js", ".tsx", ".jsx"}:
                check_file(p)
    if errors:
        print(f"SECRET_SCAN_FAIL ({len(errors)} findings):")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)
    print("SECRET_SCAN_OK: no secrets detected")


if __name__ == "__main__":
    main()
