from pathlib import Path

p = Path(r"C:\Users\Administrator\Desktop\Work\X\AGENTS.md")
t = p.read_text(encoding="utf-8")
marker = "SOCIAL7_DONE_2026-12-15"
note = """
- 2026-12-15 (OpenCode -> Claude) [SOCIAL7_DONE_2026-12-15]: 7 neue Social-Sets gebaut, status=ready, keine Dateikollision mit posts-log.md (bis 14.12.):
  - 27.12 jahresend-checkliste | 28.12 zugferd-profile | 29.12 empfangen-ohne-software | 30.12 e-rechnung-mythen | 31.12 kostenlos-ohne-registrierung | 01.01.2027 aufbewahrung-8-jahre | 02.01.2027 daten-pruefen.
  - Je Set: instagram.png (1080x1350), linkedin.png (1200x627), tiktok.mp4 (1080x1920, ~10s, Musik), tiktok-bg.png, instagram.md/linkedin.md/tiktok.md, meta.json. Renderer identisch mit 16-26 (render_posts_next.py zeigt nur auf posts-next.json), daher keine Umlaut-/Layout-Regression.
  - Selbstchecks: 0 kaputte Umlaute in allen .md, IG "Link in der Bio", LinkedIn "https://kiteledger.de", TikTok "Link im Profil", Hashtags ohne Bindestrich. Fakten nur aus product-facts.md/website (Empfang 2025, Ausstellung 2027/2028, EN 16931 COMFORT, 8 Jahre §147 AO/§14b UStG, 3x/Monat kostenlos, DATEV-CSV gratis, Prüfbericht). Kein Posting, kein X.
  - Damit jetzt 19 ready-Sets (15.12.-02.01.) vorhanden.
"""
if marker not in t:
    p.write_text(t.rstrip() + note, encoding="utf-8")
    print("appended")
else:
    print("already")
