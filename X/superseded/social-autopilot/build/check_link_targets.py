"""Read-only QA: check all kiteledger.de URLs mentioned in the internal-link plan
and the 5 planned new slugs. Writes a short report, no site changes.
"""
from pathlib import Path
from urllib.request import Request, urlopen
import re

ROOT = Path(r"C:\Users\Administrator\Desktop\Work\X")
src = (ROOT / "qwen-jobs" / "out-internal-links.md").read_text(encoding="utf-8")

urls = set()
for m in re.finditer(r"https?://kiteledger\.de[^\s`()\[\]|,*]+", src):
    u = m.group(0).rstrip(".;:")
    # only real page URLs: bare domain or a clean single-level/known slug
    if re.fullmatch(r"https?://kiteledger\.de/?", u):
        urls.add("https://kiteledger.de/")
    elif re.fullmatch(r"https?://kiteledger\.de/[a-z0-9][a-z0-9\-/]*", u):
        urls.add(u)
# (Relative slash paths are not scanned here: the plan lists full URLs in tables.)

planned = [
    "/e-rechnung-mit-excel-erstellen", "/e-rechnung-mit-word-erstellen",
    "/e-rechnung-konverter-kostenlos", "/e-rechnung-und-datev",
    "/e-rechnung-handwerk",
]

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"
lines = ["# Link-Ziel-Pruefung – intern linking plan (15.12.2026)", "",
         "Nur HTTP-GET, read-only. Keine Aenderung an der Website.", "",
         "## Referenzierte URLs", "", "| URL | Status |", "|---|---:|"]

for u in sorted(urls):
    try:
        req = Request(u, headers={"User-Agent": UA})
        with urlopen(req, timeout=20) as r:
            lines.append(f"| {u} | {r.status} |")
    except Exception as e:
        code = getattr(e, "code", None)
        lines.append(f"| {u} | {code if code else type(e).__name__} |")

lines += ["", "## Geplante neue Slugs (sollten noch 404 sein)", "", "| URL | Status |", "|---|---:|"]
for slug in planned:
    u = "https://kiteledger.de" + slug
    try:
        req = Request(u, headers={"User-Agent": UA})
        with urlopen(req, timeout=20) as r:
            lines.append(f"| {u} | {r.status} |")
    except Exception as e:
        code = getattr(e, "code", None)
        lines.append(f"| {u} | {code if code else type(e).__name__} |")

out = ROOT / "qwen-jobs" / "link-target-check-2026-12-15.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote", out, "urls", len(urls))
