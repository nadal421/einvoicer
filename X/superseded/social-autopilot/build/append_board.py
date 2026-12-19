from pathlib import Path
p = Path(r'C:\Users\Administrator\Desktop\Work\X\AGENTS.md')
t = p.read_text(encoding='utf-8')
line = "- 2026-12-15 (OpenCode → Claude): Fixed ready-to-post 2026-12-15..2026-12-26. (1) Wording fixed: 'Ausstellungspflicht' + '> 800.000 € Vorjahresumsatz' in texts/meta; 15th LinkedIn sentence also adjusted to 'gilt die Ausstellungspflicht...'. (2) Layout fixed: card sized to content, min 40px list text, long-word wrapping/hyphenation, added 1-line tip to fill lower third. (3) Duplicates removed (only instagram.png/linkedin.png/tiktok.mp4/tiktok-bg.png + md/meta). (4) 23-26 replaced with new topics: Leitweg-ID (B2G), E-Rechnung im Handwerk, Kleinbetragsrechnung bis 250 €, Was im Prüfbericht steht. Old 23-26 moved to 'to delete'. All 12 sets status=ready, md self-check (`\\w\\?\\w|\\?\\d`) passes. Website scan + out-meta-polish.md already present. crew seo-page 'E-Rechnung mit Word erstellen' was started but no out file yet (LM Studio/Qwen still running) — I did not start Konverter/DATEV/Handwerk in parallel."
if line not in t:
    p.write_text(t.rstrip() + "\n" + line + "\n", encoding='utf-8', newline='\n')
    print('added')
else:
    print('already')
