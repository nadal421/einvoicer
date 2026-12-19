import json, re

d=json.load(open(r'C:\Users\Administrator\Desktop\Work\X\social-autopilot\build\link_scan.json',encoding='utf-8'))

keywords = {
    'word': ['word', 'excel', 'bestehende pdf', 'word-rechnung'],
    'xrechnung': ['xrechnung', 'leitweg'],
    'zugferd': ['zugferd'],
    'pruefen': ['prüf', 'validator', 'validier'],
    'pdf-umwandeln': ['pdf-rechnung in e-rechnung', 'umwandeln', 'bestehende pdf-rechnung'],
    'datev': ['datev'],
    'handwerk': ['handwerk'],
    'konverter': ['konvert', 'umwand'],
}

for url, blocks in d.items():
    if not blocks: continue
    name=url.replace('https://kiteledger.de','') or '/'
    hits=[]
    for b in blocks:
        if b['tag'] not in ('p','li','h2','h3'): continue
        t=b['text']
        tl=t.lower()
        matched=[k for k, kws in keywords.items() if any(kw in tl for kw in kws)]
        if matched:
            hits.append((b['tag'], '|'.join(matched), t[:320]))
    if hits:
        print('\n==',name)
        for tag,m,t in hits[:12]:
            print(f'  [{tag}] ({m}) {t}')
