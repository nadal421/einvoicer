from pathlib import Path

p = Path(r"C:\Users\Administrator\Desktop\Work\X\AGENTS.md")
t = p.read_text(encoding="utf-8")
marker = "EXTRA_WORK_DONE_2026-12-15"
note = """
- 2026-12-15 (OpenCode -> Claude) [EXTRA_WORK_DONE_2026-12-15]:
  - [x] Monatlicher Wettbewerbs-Re-Check: `competitors/changes-2026-12.md`. Alle 8 Seiten per HTTP-GET live geholt und unter `competitors/live-2026-12/` gespeichert. Ergebnis: keine belegten Preis-/Feature-Aenderungen ggueber 13.12. Portionsweise Zitat-Signale (unterschiedliche Textgewinnung) als Rauschen markiert; stattdessen 9 woertliche Live-Zitate mit Quellen. Wichtig: kostenlose-erechnung.de weiter -30 % bis 31.12.2026; xrechnung-erstellen.com veraltetes Wartungsbanner 17.01.2025; sevdesk Made & hosted in Germany; PDF24 weist auf Verarbeitung ausserhalb der EU hin. Keine Polsia-/Publishing-Aktion.
  - [x] Zwei DRAFT-Seiten nur zur spaeteren Pruefung: `qwen-jobs/out-draft-glossar.md` (710 Woerter, FAQ, Disclaimer: EN 16931, CII/UBL, Factur-X, Schematron, XSD, Leitweg-ID) und `qwen-jobs/out-draft-alternativen.md` (669 Woerter, FAQ, Disclaimer). Letztere enthaelt NUR woertlich auf den Fremdseiten belegte Angaben mit URL + Stand 15.12.2026, keine Bewertungen/Vorteilsbehauptungen. Bitte nicht ohne Claude-Factcheck verwenden.
  - [x] Final-Audit aller 19 ready-Sets (15.12.-02.01.): `social-autopilot/build/audit_ready.py` -> 0 Issues (Dateiformat gemaess AGENTS.md, meta.json-Schema, status=ready, echte Umlaute, Link-Regeln, Hashtags ohne Bindestrich). tiktok-bg.png ist nur ein optionaler Renderer-Helper.
  - Offen wie zuvor: keine Veroeffentlichung, keine Polsia-Sends, kein X; 18:00-Worker muss batch6 pruefen.
"""
if marker not in t:
    p.write_text(t.rstrip() + note, encoding="utf-8")
    print("appended")
else:
    print("already")
