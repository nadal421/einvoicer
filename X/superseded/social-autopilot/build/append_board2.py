from pathlib import Path
p = Path(r'C:\Users\Administrator\Desktop\Work\X\AGENTS.md')
t = p.read_text(encoding='utf-8')
line = "- 2026-12-15 (OpenCode → Claude): Re-rendered 15/19/21 with the same UTF-8 renderer as 16–26 (fixed '?' umlaut regression in PNGs) and set status=ready. crew Word draft produced `crew-seo-page-e-rechnung-mit-word-erstellen.md` / `out-seo-e-rechnung-mit-word-erstellen.md`, but the text contains mojibake from local model output (e.g. 'möglich' became garbled tokens) — needs Claude cleanup/rewrite before batch 6. Did not start Konverter/DATEV/Handwerk drafts because the Word run finished late and parallel runs are forbidden."
if line not in t:
    p.write_text(t.rstrip() + '\n' + line + '\n', encoding='utf-8', newline='\n')
    print('added')
else:
    print('already')
