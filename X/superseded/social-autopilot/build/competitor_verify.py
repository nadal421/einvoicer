"""Add verified, quote-level observations to the monthly competitor report."""
from pathlib import Path
import re

ROOT = Path(r"C:\Users\Administrator\Desktop\Work\X")
COMP = ROOT / "competitors"
LIVE = COMP / "live-2026-12"

# What we look for and how we label it. Only quote what is literally on the live page.
CHECKS = [
    ("kostenlose-erechnung", r"−30 %[^.]{0,90}|bis 31\.12\.2026[^.]{0,60}", "Rabattaktion"),
    ("kostenlose-erechnung", r"Ohne Anmeldung[^.]{0,60}|Ohne Konto[^.]{0,60}", "ohne Registrierung"),
    ("xrechnung-erstellen", r"Heute \([^)]+\)[^.]{0,160}", "Wartungsbanner"),
    ("sevdesk", r"Made[^.]{0,40}hosted in Germany|hosted in Germany[^.]{0,40}", "Hosting-Aussage"),
    ("sevdesk", r"ZUGFeRD[^.]{0,70}XRechnung[^.]{0,70}", "Formate"),
    ("pdf24", r"100% kostenfrei[^.]{0,60}|Keine Limits[^.]{0,60}", "Kostenlos-/Limit-Aussage"),
    ("pdf24", r"außerhalb der EU[^.]{0,100}", "Datenverarbeitung Drittland"),
    ("b2brouter", r"unter 10[^.]{0,40}€|24 Transaktionen[^.]{0,60}", "Preis/Gratis-Limit"),
    ("lexware", r"Wo der Generator[^.]{0,100}|Word-Dokument[^.]{0,90}", "Ehrlichkeits-/Schmerz-Aussage"),
]

lines = []
for site, pat, label in CHECKS:
    p = LIVE / f"{site}.txt"
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    hits = re.findall(pat, txt, flags=re.I)
    if hits:
        q = " / ".join(re.sub(r"\s+", " ", h).strip() for h in hits[:3])
        lines.append(f"- **{site} – {label}:** „{q}“")

report = COMP / "changes-2026-12.md"
t = report.read_text(encoding="utf-8")
t = t.replace("demLive-Stand", "dem Live-Stand")

marker = "## Verifizierte Beobachtungen (Live-Zitate)"
block = [marker, ""]
block += lines if lines else ["- Keine treffsicheren Zitate gefunden."]
block += [
    "",
    "Diese Zitate sind wörtlich aus den am 15.12. gespeicherten Live-Seiten. "
    "Die Frequenz-Tabelle oben ist nur ein Signal-Rauschen-Vergleich (unterschiedliche "
    "Textgewinnung), kein belegter Preis-/Feature-Wechsel. Für inhaltliche Aussagen "
    "immer die Live-Zitate nutzen.",
    "",
]
if marker not in t:
    insert_at = t.index("## Einordnung für KiteLedger")
    t = t[:insert_at] + "\n".join(block) + "\n" + t[insert_at:]
    report.write_text(t, encoding="utf-8")
    print("added verified section,", len(lines), "quotes")
else:
    print("section exists")
