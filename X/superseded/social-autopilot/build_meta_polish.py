import json, re, urllib.request, pathlib

urls = [
    "https://kiteledger.de/",
    "https://kiteledger.de/preise",
    "https://kiteledger.de/so-funktionierts",
    "https://kiteledger.de/faq",
    "https://kiteledger.de/ratgeber",
    "https://kiteledger.de/e-rechnung-pruefen",
    "https://kiteledger.de/zugferd-rechnung-erstellen",
    "https://kiteledger.de/leitweg-id",
    "https://kiteledger.de/e-rechnung-fuer-freiberufler",
    "https://kiteledger.de/e-rechnung-fuer-kleinunternehmen",
    "https://kiteledger.de/e-rechnung-erstellen",
    "https://kiteledger.de/pdf-rechnung-in-e-rechnung-umwandeln",
    "https://kiteledger.de/xrechnung-erstellen",
    "https://kiteledger.de/e-rechnung-pflicht-2027",
    "https://kiteledger.de/zugferd-rechnung-pruefen",
    "https://kiteledger.de/pdf-zu-zugferd",
    "https://kiteledger.de/en",
    "https://kiteledger.de/en/pricing",
    "https://kiteledger.de/agb",
    "https://kiteledger.de/datenschutz",
    "https://kiteledger.de/impressum",
    "https://kiteledger.de/avv",
]

# Proposed new meta (facts only from product-facts.md / MARKETING-SYSTEM rules)
# German pages: German. English pages: English.
proposals = {
    "https://kiteledger.de/": {
        "new_title": "PDF in ZUGFeRD-E-Rechnung umwandeln | KiteLedger",
        "new_desc": "PDF-Rechnung hochladen, Daten prüfen, ZUGFeRD (EN 16931) mit Prüfbericht herunterladen. 3 Konvertierungen pro Monat kostenlos, ohne Registrierung.",
    },
    "https://kiteledger.de/preise": {
        "new_title": "Preise für ZUGFeRD & XRechnung | KiteLedger",
        "new_desc": "3 Konvertierungen pro Monat kostenlos. Einmalige Pakete: Einzel 0,90 €, Starter 4,90 €, Pro 9,90 €, Business 19,90 €. Keine Abo-Pflicht.",
    },
    "https://kiteledger.de/so-funktionierts": {
        "new_title": "So funktioniert KiteLedger | PDF zu ZUGFeRD",
        "new_desc": "In 3 Schritten: PDF hochladen, Daten prüfen, ZUGFeRD-E-Rechnung mit Prüfbericht (XSD, Schematron) herunterladen. Ohne Registrierung starten.",
    },
    "https://kiteledger.de/faq": {
        "new_title": "FAQ zur E-Rechnung & ZUGFeRD | KiteLedger",
        "new_desc": "Antworten zu E-Rechnungspflicht, ZUGFeRD, XRechnung, Empfangspflicht, Aufbewahrung (8 Jahre, § 147 AO, § 14b UStG) und KiteLedger.",
    },
    "https://kiteledger.de/ratgeber": {
        "new_title": "E-Rechnung Ratgeber für Freiberufler | KiteLedger",
        "new_desc": "Ratgeber zu E-Rechnung, ZUGFeRD, XRechnung und Pflichten für Freiberufler und Kleinunternehmen in Deutschland. Klar und praxisnah erklärt.",
    },
    "https://kiteledger.de/e-rechnung-pruefen": {
        "new_title": "E-Rechnung prüfen: ZUGFeRD & XRechnung Validator",
        "new_desc": "ZUGFeRD oder XRechnung hochladen und technisch prüfen (XSD, Schematron, Summenabgleich). Prüfbericht als Ergebnis. Kostenlos testen.",
    },
    "https://kiteledger.de/zugferd-rechnung-erstellen": {
        "new_title": "ZUGFeRD-Rechnung erstellen aus PDF | KiteLedger",
        "new_desc": "PDF-Rechnung hochladen, Daten prüfen und ZUGFeRD (EN 16931, COMFORT) mit Prüfbericht herunterladen. 3 Konvertierungen pro Monat kostenlos.",
    },
    "https://kiteledger.de/leitweg-id": {
        "new_title": "Leitweg-ID einfach erklärt | XRechnung | KiteLedger",
        "new_desc": "Was ist die Leitweg-ID, wer braucht sie und wo kommt sie in die XRechnung? Kurze Erklärung für Freiberufler und Kleinunternehmen.",
    },
    "https://kiteledger.de/e-rechnung-fuer-freiberufler": {
        "new_title": "E-Rechnung für Freiberufler: Pflichten & Ablauf",
        "new_desc": "Was Freiberufler zur E-Rechnung wissen müssen: Empfang ab 2025, Ausstellen 2027/2028, ZUGFeRD aus PDF erstellen. 3x kostenlos pro Monat.",
    },
    "https://kiteledger.de/e-rechnung-fuer-kleinunternehmen": {
        "new_title": "E-Rechnung für Kleinunternehmen: Was gilt?",
        "new_desc": "E-Rechnung für Kleinunternehmen: Empfangspflicht seit 2025, Ausstellen nach Umsatz, Aufbewahrung 8 Jahre (§ 147 AO, § 14b UStG).",
    },
    "https://kiteledger.de/e-rechnung-erstellen": {
        "new_title": "E-Rechnung erstellen aus PDF | KiteLedger",
        "new_desc": "PDF-Rechnung in ZUGFeRD (EN 16931) oder XRechnung umwandeln. Daten prüfen, Prüfbericht erhalten, Datei herunterladen. 3x pro Monat gratis.",
    },
    "https://kiteledger.de/pdf-rechnung-in-e-rechnung-umwandeln": {
        "new_title": "PDF in E-Rechnung umwandeln | ZUGFeRD | KiteLedger",
        "new_desc": "Bestehende PDF-Rechnung in eine ZUGFeRD-E-Rechnung (EN 16931) umwandeln. Mit XSD/Schematron-Prüfung. 3 Konvertierungen monatlich kostenlos.",
    },
    "https://kiteledger.de/xrechnung-erstellen": {
        "new_title": "XRechnung aus PDF erstellen | KiteLedger",
        "new_desc": "PDF-Rechnung hochladen und als XRechnung oder ZUGFeRD (EN 16931) ausgeben. Mit Leitweg-ID und Prüfbericht. 3x pro Monat kostenlos.",
    },
    "https://kiteledger.de/e-rechnung-pflicht-2027": {
        "new_title": "E-Rechnung Pflicht 2027/2028: Was gilt? | KiteLedger",
        "new_desc": "E-Rechnungspflicht im B2B: Empfang seit 2025, Ausstellen ab 2027 (>800.000 € Umsatz) bzw. 2028 für alle. Ausnahmen und nächste Schritte.",
    },
    "https://kiteledger.de/zugferd-rechnung-pruefen": {
        "new_title": "ZUGFeRD-Rechnung prüfen – kostenlos | KiteLedger",
        "new_desc": "ZUGFeRD-Datei hochladen und prüfen: XSD, Schematron und Summenabgleich. Prüfbericht sofort sehen. 3 Prüfungen pro Monat kostenlos.",
    },
    "https://kiteledger.de/pdf-zu-zugferd": {
        "new_title": "PDF zu ZUGFeRD umwandeln | KiteLedger",
        "new_desc": "PDF-Rechnung in ZUGFeRD (EN 16931, COMFORT) konvertieren. Daten prüfen, Prüfbericht erhalten, herunterladen. Ohne Registrierung starten.",
    },
    "https://kiteledger.de/en": {
        "new_title": "Convert PDF to ZUGFeRD E-Invoice | KiteLedger",
        "new_desc": "Upload a PDF invoice, review data, download a ZUGFeRD (EN 16931) e-invoice with validation report. 3 free conversions per month.",
    },
    "https://kiteledger.de/en/pricing": {
        "new_title": "Pricing for ZUGFeRD & XRechnung | KiteLedger",
        "new_desc": "3 free conversions per month. One-time packs: Single €0.90, Starter €4.90, Pro €9.90, Business €19.90. No subscription.",
    },
    "https://kiteledger.de/agb": {
        "new_title": "Allgemeine Geschäftsbedingungen | KiteLedger",
        "new_desc": "Allgemeine Geschäftsbedingungen (AGB) für die Nutzung von KiteLedger, dem Online-Tool zur Umwandlung von PDF-Rechnungen in E-Rechnungen.",
    },
    "https://kiteledger.de/datenschutz": {
        "new_title": "Datenschutzerklärung | KiteLedger",
        "new_desc": "Datenschutzerklärung von KiteLedger: welche Daten verarbeitet werden, zu welchen Zwecken und welche Rechte du hast.",
    },
    "https://kiteledger.de/impressum": {
        "new_title": "Impressum | KiteLedger",
        "new_desc": "Impressum von KiteLedger, Giorgos Antoniou, Berlin. Kontakt und Anbieterkennzeichnung gemäß § 5 DDG.",
    },
    "https://kiteledger.de/avv": {
        "new_title": "Auftragsverarbeitungsvertrag (AVV) | KiteLedger",
        "new_desc": "Auftragsverarbeitungsvertrag (AVV) für KiteLedger gemäß Art. 28 DSGVO. Informationen zur Verarbeitung von Rechnungsdaten.",
    },
}


def fetch(u):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        html = r.read().decode("utf-8", "replace")
        status = r.status
    except Exception as e:
        return {"status": getattr(e, "code", "ERR"), "title": "", "desc": ""}
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    title = re.sub(r"\s+", " ", title.group(1)).strip() if title else ""
    desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', html, re.I | re.S)
    if not desc:
        desc = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']description["\']', html, re.I | re.S)
    desc = re.sub(r"\s+", " ", desc.group(1)).strip() if desc else ""
    return {"status": status, "title": title, "desc": desc}


rows = []
for u in urls:
    live = fetch(u)
    prop = proposals.get(u, {"new_title": "", "new_desc": ""})
    rows.append({
        "url": u,
        "status": live["status"],
        "old_title": live["title"],
        "old_title_len": len(live["title"]),
        "old_desc": live["desc"],
        "old_desc_len": len(live["desc"]),
        "new_title": prop["new_title"],
        "new_title_len": len(prop["new_title"]),
        "new_desc": prop["new_desc"],
        "new_desc_len": len(prop["new_desc"]),
    })

out = pathlib.Path(r"C:\Users\Administrator\Desktop\Work\X\qwen-jobs\out-meta-polish.md")
lines = []
lines.append("# Meta-Polish (Batch 6) – Titel & Beschreibungen")
lines.append("")
lines.append("<!-- DRAFT for batch 6, needs Claude check -->")
lines.append("")
lines.append("Quelle der Fakten: `qwen-jobs/product-facts.md` und `MARKETING-SYSTEM.md`. Keine erfundenen Zahlen/Kunden/Zertifikate. Keine Behauptung \"Daten bleiben in der EU\". Aufbewahrung nur mit § 147 AO / § 14b UStG.")
lines.append("")
lines.append("Alte Werte live gelesen am 2026-12-15 (urllib, aus dem HTML der Seite).")
lines.append("")
lines.append("| URL | Status | Titel alt (live) | L | Titel neu | L | Beschreibung alt (live) | L | Beschreibung neu | L |")
lines.append("|---|---:|---|---:|---|---:|---|---:|---|---:|")
for r in rows:
    def esc(s):
        return s.replace("|", "\\|").replace("\n", " ").strip()
    lines.append(
        f"| {r['url']} | {r['status']} | {esc(r['old_title'])} | {r['old_title_len']} | {esc(r['new_title'])} | {r['new_title_len']} | {esc(r['old_desc'])} | {r['old_desc_len']} | {esc(r['new_desc'])} | {r['new_desc_len']} |"
    )

lines.append("")
lines.append("## Hinweise")
lines.append("- `/en` und `/en/pricing` haben live `lang=\"de\"` (separates Technik-Thema, nicht Meta).")
lines.append("- `/avv` hat live keinen Canonical-Tag (Technik-Thema).")
lines.append("- `/checkliste` liefert 404 (nicht in dieser Meta-Tabelle; separater Fix).")
lines.append("- Für EN-Seiten wurden englische Meta-Texte vorgeschlagen; Fakten identisch zum Produkt.")
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("ok", len(rows))
for r in rows:
    if r["new_title_len"]>60 or r["new_desc_len"]>155:
        print("WARN length", r["url"], r["new_title_len"], r["new_desc_len"])
