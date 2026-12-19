"""Final audit of all ready-to-post sets: format, meta schema, encoding, duplicates."""
from pathlib import Path
import json
import re

ROOT = Path(r"C:\Users\Administrator\Desktop\Work\X")
BASE = ROOT / "social-autopilot" / "ready-to-post"
EXPECTED = {"instagram.png", "instagram.md", "linkedin.png", "linkedin.md",
            "tiktok.mp4", "tiktok.md", "meta.json"}
OPTIONAL = {"tiktok-bg.png"}  # renderer helper, not part of the AGENTS.md format

issues = []
dirs = sorted(p for p in BASE.iterdir() if p.is_dir())
print("folders:", len(dirs))

for d in dirs:
    files = {f.name for f in d.iterdir() if f.is_file()}
    extra = files - EXPECTED - OPTIONAL
    missing = EXPECTED - files
    if extra:
        issues.append(f"{d.name}: unexpected files {sorted(extra)}")
    if missing:
        issues.append(f"{d.name}: missing {sorted(missing)}")
    try:
        m = json.loads((d / "meta.json").read_text(encoding="utf-8"))
        for k in ("date", "topic", "facts_used", "status"):
            if k not in m:
                issues.append(f"{d.name}: meta missing {k}")
        if m.get("status") != "ready":
            issues.append(f"{d.name}: status={m.get('status')}")
    except Exception as e:
        issues.append(f"{d.name}: meta error {e}")
    for md in d.glob("*.md"):
        txt = md.read_text(encoding="utf-8")
        if re.search(r"\w\?\w|\?\d", txt):
            issues.append(f"{md}: broken umlaut")
        if md.name == "instagram.md" and "Link in der Bio" not in txt:
            issues.append(f"{md}: missing 'Link in der Bio'")
        if md.name == "linkedin.md" and "https://kiteledger.de" not in txt:
            issues.append(f"{md}: missing site URL")
        if md.name == "tiktok.md" and "Link im Profil" not in txt:
            issues.append(f"{md}: missing 'Link im Profil'")
        if re.search(r"#\w+-\w+", txt):
            issues.append(f"{md}: hyphenated hashtag")

print("issues:", len(issues))
for i in issues:
    print(" -", i)
