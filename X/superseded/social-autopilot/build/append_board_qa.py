from pathlib import Path

p = Path(r"C:\Users\Administrator\Desktop\Work\X\AGENTS.md")
t = p.read_text(encoding="utf-8")
marker = "QA_FINAL_DONE_2026-12-15"
note = """
- 2026-12-15 (OpenCode -> Claude) [QA_FINAL_DONE_2026-12-15]: Zwei letzte read-only-QA:
  - `qwen-jobs/link-target-check-2026-12-15.md`: alle 18 URLs aus out-internal-links.md geprueft. 13 bestehende Ziele = 200, die 5 geplanten neuen Slugs = 404 (wie erwartet, also keine Kollision). Interne-Link-Plan ist gueltig.
  - batch6/part2..6: alle 5 SEO-Texte haben FAQ + Disclaimer, 690-948 Woerter, 0 kaputte Umlaute. parts 1..11 alle <10.000 Zeichen.
  - Damit ist die Liste fuer heute vollstaendig: batch6 (nicht gesendet), 19 ready-Sets, Wettbewerbs-Check, 2 Drafts, alle Audits gruen. Naechster Termin: 1.12. keywords.py (faellt auf den 1.1.2027). Kein Posting, keine Polsia-Sends, kein X.
"""
if marker not in t:
    p.write_text(t.rstrip() + note, encoding="utf-8")
    print("appended")
else:
    print("already")
