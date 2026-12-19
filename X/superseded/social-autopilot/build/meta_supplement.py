"""Build out-meta-polish-supplement.md for the two /en pages wrongly marked 404."""
from pathlib import Path
from urllib.request import Request, urlopen
import re
import html

ROOT = Path(r"C:\Users\Administrator\Desktop\Work\X")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"
URLS = ["https://kiteledger.de/en/e-rechnung-fuer-kleinunternehmen",
        "https://kiteledger.de/en/e-rechnung-pruefen"]

PROPOSALS = {
    URLS[0]: {
        "title": "E-Invoicing for Small Businesses | KiteLedger",
        "desc": ("Small businesses must be able to receive e-invoices since 1 Jan 2025. "
                 "Issuing is exempt under § 19 UStG. Convert PDFs to ZUGFeRD with KiteLedger."),
    },
    URLS[1]: {
        "title": "Free ZUGFeRD & XRechnung Checker | KiteLedger",
        "desc": ("Check ZUGFeRD PDFs and XRechnung XML for free. No account, no credits, "
                 "no conversion. See format, XML rules and a technical report."),
    },
}

lines = [
    "# Meta-Polish Nachtrag – zwei /en-Seiten (15.12.2026)", "",
    "Die Datei `out-meta-polish.md` markierte diese zwei Seiten als 404 und ließ sie "
    "weg. Der vollständige Sitemap-Scan (`website-scan-full-2026-12-15.md`) und eine "
    "zweite direkte Prüfung zeigen: **beide sind HTTP 200** und haben `lang=\"de\"` "
    "(gehört in T1 des Batch-6-TECH-Tasks). Der Batch 6 ist bereits gebaut und "
    "enthält diese Seite **nicht** – dieser Nachtrag ist für die nächste Runde oder "
    "als Ergänzung durch den 18:00-Worker gedacht. Kein Senden, kein Publishing.", "",
    "| URL | Status | lang | Titel alt | Neu (≤60) | Desc alt | Neu (≤155) |",
    "|---|---:|---|---|---|---|---|",
]

for u in URLS:
    with urlopen(Request(u, headers={"User-Agent": UA}), timeout=20) as r:
        t = r.read().decode("utf-8", errors="replace")
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", t)
    desc = re.search(r'(?is)<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', t)
    old_t = html.unescape(title.group(1)).strip() if title else ""
    old_d = html.unescape(desc.group(1)).strip() if desc else ""
    p = PROPOSALS[u]
    assert len(p["title"]) <= 60, (u, len(p["title"]))
    assert len(p["desc"]) <= 155, (u, len(p["desc"]))
    def cell(v):
        return v.replace("|", "\\|")
    lines.append(f"| {u} | 200 | de | {cell(old_t)} ({len(old_t)}) | "
                 f"{cell(p['title'])} ({len(p['title'])}) | "
                 f"{cell(old_d)} ({len(old_d)}) | {cell(p['desc'])} ({len(p['desc'])}) |")

lines += [
    "", "## Hinweise", "",
    "- Fakten nur aus `qwen-jobs/product-facts.md`: Empfang seit 1.1.2025; "
    "Ausstellung nach § 19 UStG ausgenommen; Konvertierung in ZUGFeRD "
    "(EN 16931, COMFORT); 3 Konvertierungen pro Kalendermonat kostenlos, ohne "
    "Registrierung; Prüfbericht mit XSD/Schematron und Summenabgleich.",
    "- Keine Behauptung „Daten bleiben in der EU“, keine Zertifikate, keine "
    "Kundenzahlen. GoBD nur zusammen mit § 147 AO / § 14b UStG.",
    "- `lang=\"de\"` auf beiden Seiten muss in `lang=\"en\"` geändert werden "
    "(siehe Batch 6, TASK TECH T1).",
    "- Englische Texte bleiben inhaltlich identisch mit den deutschen Seiten.",
    "",
]

out = ROOT / "qwen-jobs" / "out-meta-polish-supplement.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("wrote", out)
