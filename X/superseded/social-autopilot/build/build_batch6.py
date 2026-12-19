"""Build batch6/part1..N.md (<=10,000 chars each) from the finished drafts.
Read-only with respect to sources; writes only into batch6/.
"""
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\Work\X")
OUT = ROOT / "batch6"
OUT.mkdir(exist_ok=True)

def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")

def strip_comments(text):
    """Remove HTML comment blocks (fact-check / draft markers) — internal only."""
    import re
    return re.sub(r"<!--.*?-->\n?", "", text, flags=re.S).strip()

# ---- SEO pages -------------------------------------------------------------
seo = [
    ("E-Rechnung mit Excel erstellen", "qwen-jobs/out-seo-e-rechnung-mit-excel-erstellen.md",
     "/e-rechnung-mit-excel-erstellen"),
    ("E-Rechnung mit Word erstellen", "qwen-jobs/out-seo-e-rechnung-mit-word-erstellen.md",
     "/e-rechnung-mit-word-erstellen"),
    ("E-Rechnung Konverter kostenlos", "qwen-jobs/out-seo-e-rechnung-konverter-kostenlos.md",
     "/e-rechnung-konverter-kostenlos"),
    ("E-Rechnung und DATEV", "qwen-jobs/out-seo-e-rechnung-und-datev.md",
     "/e-rechnung-und-datev"),
    ("E-Rechnung im Handwerk", "qwen-jobs/out-seo-e-rechnung-handwerk.md",
     "/e-rechnung-handwerk"),
]

# ---- technical / small fixes task -----------------------------------------
tech = """=== TASK TECH - Technische Fixes + Inhalte (Batch 6) ===

Bitte alles live mit curl/urllib verifizieren und im Report bestaetigen.

T1. /en und /en/pricing (und alle /en/*): <html lang="de"> -> <html lang="en">.
    Betroffen laut website-scan-2026-12-15.md: https://kiteledger.de/en und
    https://kiteledger.de/en/pricing. Auf allen englischen Seiten lang="en" setzen.

T2. Cache-Control: content pages liefern aktuell
    "Cache-Control: stale-while-revalidate=86400, private" (cf-cache-status DYNAMIC).
    "private" entfernen und stattdessen senden:
    "Cache-Control: public, s-maxage=3600, stale-while-revalidate=86400".
    NICHT auf /bestellen, /bestellen/<plan>, Account-Bereichen, API-Endpunkten
    oder anything mit personenbezogenen Daten anwenden.

T3. /avv: self-canonical fehlt (website-scan 2026-12-15.md). Canonical auf
    https://kiteledger.de/avv ergaenzen.

T4. /checkliste und Checkliste-PDF liefern 404. Die Datei liegt bereit unter:
    C:\\Users\\Administrator\\Desktop\\Work\\.claude\\kiteledger-growth\\KiteLedger-Checkliste-E-Rechnung-2027.pdf
    Bitte:
    - PDF unter einer stabilen URL oeffentlich bereitstellen (z. B.
      /checkliste/e-rechnung-2027.pdf oder /downloads/KiteLedger-Checkliste-E-Rechnung-2027.pdf),
      mit Content-Type application/pdf und Cache-Control public.
    - /checkliste als Landingpage anlegen (H1, kurze Einleitung, 3-5 Bulletpoints
      zum Inhalt der Checkliste, Download-Button, FAQ, self-canonical).
    - Verlinkung von /ratgeber und der Startseite auf /checkliste ergaenzen.
    - Pruefen, dass die alte/erwartete PDF-URL nicht weiter 404 liefert
      (Redirect auf die neue URL, falls noetig).

T5. OCR-Qualitaetscheck (aus ROADMAP 14 Dec, Converter-Test):
    Beim Test mit einer fiktiven Rechnung hat die OCR Rechnungsnummer, Datumsangaben,
    Steuernummern, IBAN und die Einheit C62 erkannt, aber BEIDE Adressen,
    ALLE drei Positionen und den Gesamtbetrag uebersehen - diese mussten manuell
    nachgetragen werden. Ergebnis war GELB, nicht GRUEN.
    Bitte pruefen und, falls klein moeglich, beheben:
    - Erkennung von Verkaeufer- und Kaeuferadresse verbessern.
    - Positionen (Beschreibung, Menge, Einzelpreis) zuverlaessiger auslesen.
    - Gesamtbetrag / Summenzeile sicher erkennen und mit dem Summenabgleich abgleichen.
    - Falls nicht kurzfristig loesbar: im UI einen klaren Hinweis ergaenzen, dass
      Adressen, Positionen und Betrag immer manuell geprueft werden muessen.
    Keine neuen Zahlen oder Zertifikate erfinden; eine unabhaengige PDF/A-3-
    Konformitaetspruefung wird nicht angeboten.

T6. Meta-Polish: Titel >60 und Description >155 gemaess
    qwen-jobs/out-meta-polish.md (siehe PART META). Alte Werte stammen live aus
    website-scan-2026-12-15-meta.json. Neue Titel <=60, Descriptions <=155 Zeichen.
    GoBD nur zusammen mit § 147 AO / § 14b UStG erwaehnen. Keine Behauptung
    "Daten bleiben in der EU".

T7. Interne Verlinkung: gemaess qwen-jobs/out-internal-links.md (PART LINKS).
    Ziel: keine neue Seite ohne mindestens 2 interne Links. Ankertexte natuerlich.
"""

def split_text(text, maxchars=9500):
    """Split by lines, keeping a header line with each chunk."""
    lines = text.splitlines(keepends=True)
    chunks, cur = [], ""
    for ln in lines:
        if len(cur) + len(ln) > maxchars and cur:
            chunks.append(cur)
            cur = ln
        else:
            cur += ln
    if cur:
        chunks.append(cur)
    return chunks

parts = []
header = """BATCH 6 - SAFE TO START (all parts present). Bitte als EINE Aufgabe abarbeiten
und danach einen kurzen Report schreiben. NICHT veroeffentlichen, NICHT Polsia-senden.
Fakten nur gemaess qwen-jobs/product-facts.md und MARKETING-SYSTEM.md.
Alle Ausgaben UTF-8. Alle Texte vor Livegang auf Umlaute (ä ö ü ß € §) pruefen.
"""
# header / overview
parts.append(header)

# SEO pages
for i, (title, rel, url) in enumerate(seo, start=1):
    body = strip_comments(read(rel))
    block = (f"=== SEO TEXT {i} - {title} ({url}) ===\n\n"
             f"Neue Seite anlegen: {url}. Gleiches Layout wie /xrechnung-erstellen "
             "(Konverter-Box unter dem ersten Absatz, FAQ als FAQPage-JSON-LD, "
             "sitemap, Footer, /ratgeber-Links). Die letzten zwei Zeilen sind "
             "Meta-Title und Meta-Description.\n\n" + body + "\n")
    if len(block) > 9800:
        raise SystemExit(f"SEO block too long: {title} {len(block)}")
    parts.append(block)

# Meta polish (split)
meta = ("=== TASK META - Meta-Polish (Titel/Description) ===\n\n" +
        strip_comments(read("qwen-jobs/out-meta-polish.md")) + "\n")
mchunks = split_text(meta)
for j, ch in enumerate(mchunks, start=1):
    parts.append(f"=== META PART {j}/{len(mchunks)} ===\n\n" + ch)

# Internal links (split)
links = ("=== TASK LINKS - Interne Verlinkung ===\n\n" +
         strip_comments(read("qwen-jobs/out-internal-links.md")) + "\n")
lchunks = split_text(links)
for j, ch in enumerate(lchunks, start=1):
    parts.append(f"=== LINKS PART {j}/{len(lchunks)} ===\n\n" + ch)

# Tech fixes
parts.append(tech)

# safety split tech if needed
final_parts = []
for p in parts:
    if len(p) <= 10000:
        final_parts.append(p)
    else:
        for k, ch in enumerate(split_text(p), start=1):
            final_parts.append(ch)

N = len(final_parts)
for idx, content in enumerate(final_parts, start=1):
    out = OUT / f"part{idx}.md"
    prefix = f"BATCH 6 - PART {idx} OF {N}. " + (
        "SAFE TO START: alle Teile vorhanden." if idx == 1 else "Don't start before part 1.")
    out.write_text(prefix + "\n\n" + content, encoding="utf-8")
    print(out.name, len(prefix + "\n\n" + content))
