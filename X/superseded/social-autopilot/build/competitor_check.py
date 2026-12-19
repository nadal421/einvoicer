"""Monthly competitor re-check: fetch live pages, extract price/feature signals,
diff against the cached snapshots, and write competitors/changes-2026-12.md.
Read-only on the site (plain HTTP GET). Writes only into competitors/live-2026-12/.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
import re
import html
import json

ROOT = Path(r"C:\Users\Administrator\Desktop\Work\X")
COMP = ROOT / "competitors"
LIVE = COMP / "live-2026-12"
LIVE.mkdir(exist_ok=True)

SITES = [
    ("b2brouter", "https://www.b2brouter.net/de/kostenlose-elektronische-fakturierung/",
     "b2brouter_net_de_rechnungsprogramm-online-und-kost.txt"),
    ("cleartax", "https://www.cleartax.com/de/en/convert-pdf-to-e-invoice-germany",
     "cleartax_com_de_en_convert-pdf-to-e-invoice-german.txt"),
    ("kostenlose-erechnung", "https://kostenlose-erechnung.de/",
     "kostenlose-erechnung_de_.txt"),
    ("lexware", "https://www.lexware.de/tools/e-rechnung-generator/",
     "lexware_de_tools_e-rechnung-generator_.txt"),
    ("sevdesk", "https://sevdesk.de/e-rechnungsgenerator/",
     "sevdesk_de_e-rechnungsgenerator_.txt"),
    ("swifdoo", "https://www.swifdoo.com/de/artikel/pdf-in-zugferd-umwandeln",
     "swifdoo_com_de_artikel_pdf-in-zugferd-umwandeln.txt"),
    ("pdf24", "https://tools.pdf24.org/de/pdf-in-e-rechnung-umwandeln",
     "tools_pdf24_org_de_pdf-zu-e-rechnung.txt"),
    ("xrechnung-erstellen", "https://www.xrechnung-erstellen.com/",
     "xrechnung-erstellen_com_.txt"),
]

# Signals we track. Regex -> label. Case-insensitive on the flattened text.
SIGNALS = {
    "price_euro": r"\b\d{1,3}[.,]\d{2}\s?€",
    "price_month": r"\b\d{1,3}[.,]\d{2}\s?€\s*(?:/|pro|im)\s*Monat",
    "free_per_month": r"\b\d{1,3}\s*(?:x|mal)?\s*(?:pro|im)\s*Kalendermonat|gratis pro Monat|kostenlos pro Monat",
    "registration": r"ohne Registrierung|ohne Anmeldung|ohne Konto",
    "abo": r"kein Abo|ohne Abo|monatlich kündbar|Auto-Verlängerung|Abo",
    "zugferd": r"ZUGFeRD",
    "xrechnung": r"XRechnung",
    "en16931": r"EN\s?16931",
    "leitweg": r"Leitweg-ID",
    "datev": r"DATEV",
    "peppol": r"Peppol",
    "germany_host": r"Server in Deutschland|hosted in Germany|in Deutschland gehostet|Rechenzentrum in Deutschland",
    "eu_data": r"außerhalb der EU|außerhalb Europas|Drittland|outside the EU",
    "retention": r"gelöscht|Löschfrist|1 Stunde|24 Stunden",
    "batch": r"Stapelverarbeitung|mehrere Dateien|Batch",
}

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/122.0 Safari/537.36")


def fetch(url):
    req = Request(url, headers={"User-Agent": UA, "Accept-Language": "de,en;q=0.8"})
    with urlopen(req, timeout=25) as r:
        return r.status, r.read().decode("utf-8", errors="replace"), dict(r.headers)


def flatten(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


def norm(t):
    return re.sub(r"\s+", " ", t.lower()).strip()


def signals(text):
    out = {}
    for label, pat in SIGNALS.items():
        hits = re.findall(pat, text, flags=re.I)
        out[label] = len(hits)
    return out


def load_cached(name):
    p = COMP / name
    if not p.exists():
        return ""
    return flatten(p.read_text(encoding="utf-8", errors="replace"))


report = [
    "# Wettbewerber-Veränderungen – 2026-12",
    "",
    "Monatlicher Re-Check (nur öffentlich erreichbare Seiten, reine HTTP-GET-Anfragen). "
    "Vergleich der am 13.12.2026 gespeicherten Textauszüge mit demLive-Stand vom 15.12.2026. "
    "Keine Konten, keine Polsia-Sends, kein Publishing. Preise/Features sind nur das, "
    "was auf der Seite sichtbar ist – keine weiterführenden Behauptungen.",
    "",
    "## Ergebnisübersicht",
    "",
    "| Anbieter | Status | Live-Signale (Änderung) |",
    "|---|---|---|",
]

details = []
for name, url, cached in SITES:
    try:
        status, raw, headers = fetch(url)
        txt = flatten(raw)
        (LIVE / f"{name}.html").write_text(raw, encoding="utf-8")
        (LIVE / f"{name}.txt").write_text(txt, encoding="utf-8")
        sig = signals(txt)
        cache_sig = signals(load_cached(cached))
        changed = {k: (cache_sig[k], sig[k]) for k in sig if sig[k] != cache_sig[k]}
        if status == 200:
            headline = "erreichbar"
        else:
            headline = f"HTTP {status}"
        diff = ", ".join(
            f"{k}: {a}->{b}" for k, (a, b) in sorted(changed.items())
        ) or "keine Signal-Änderung"
        report.append(f"| {name} | {headline} | {diff} |")
        details.append((name, url, status, sig, cache_sig, changed, txt[:400]))
    except (URLError, HTTPError, TimeoutError, Exception) as e:
        report.append(f"| {name} | FEHLER | {type(e).__name__}: {str(e)[:80]} |")
        details.append((name, url, None, {}, {}, {}, str(e)))

report += ["", "## Details", ""]
for name, url, status, sig, cache_sig, changed, preview in details:
    report.append(f"### {name} – {url}")
    report.append("")
    if status is None:
        report.append(f"Nicht abrufbar: {preview}")
        report.append("")
        continue
    report.append("Live-Signale (Anzahl Treffer): " + ", ".join(
        f"{k}={v}" for k, v in sorted(sig.items()) if v
    ))
    report.append("")
    if changed:
        report.append("Geänderte Signale (Alt -> Neu): " + ", ".join(
            f"{k}: {a}->{b}" for k, (a, b) in sorted(changed.items())
        ))
    else:
        report.append("Keine geänderten Tracking-Signale gegenüber dem Auszug vom 13.12.")
    report.append("")
    report.append("Live-Auszug (erste 400 Zeichen): " + preview)
    report.append("")

report += [
    "## Einordnung für KiteLedger",
    "",
    "- Nur verifizierte, auf den Seiten sichtbare Angaben übernehmen. Keine neuen Zahlen, "
    "Kundenstimmen, Zertifikate oder EU-Data-Claims erfinden.",
    "- Auffällige Preis-/Konditionenänderungen zuerst im Live-HTML gegenprüfen, bevor sie "
    "in SEO-Texte oder Social-Captions wandern.",
    "- Der KiteLedger-Vorteil bleibt: Prüfbericht als Dokument, 3 Konvertierungen/Monat "
    "ohne Registrierung, Einmalzahlung ohne Abo, DATEV-CSV auch im kostenlosen Plan.",
    "",
]

out = COMP / "changes-2026-12.md"
out.write_text("\n".join(report), encoding="utf-8")
print("wrote", out)
for name, url, status, *_ in details:
    print(name, status)
