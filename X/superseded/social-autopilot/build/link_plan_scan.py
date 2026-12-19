import re, json, urllib.request
from html import unescape

URLS = [
    "https://kiteledger.de/",
    "https://kiteledger.de/preise",
    "https://kiteledger.de/so-funktionierts",
    "https://kiteledger.de/faq",
    "https://kiteledger.de/ratgeber",
    "https://kiteledger.de/e-rechnung-fuer-freiberufler",
    "https://kiteledger.de/e-rechnung-fuer-kleinunternehmen",
    "https://kiteledger.de/e-rechnung-pflicht-2027",
    "https://kiteledger.de/ratgeber/zugferd-vs-xrechnung",
    "https://kiteledger.de/ratgeber/e-rechnung-kleinunternehmer",
    "https://kiteledger.de/ratgeber/e-rechnung-empfangen",
    "https://kiteledger.de/ratgeber/e-rechnung-ohne-software-umstellen",
    "https://kiteledger.de/ratgeber/e-rechnung-ab-2027-freiberufler",
    "https://kiteledger.de/ratgeber/aufbewahrung-e-rechnungen-10-jahre",
    "https://kiteledger.de/ratgeber/erechnung-formate",
    "https://kiteledger.de/ratgeber/e-rechnung-faq",
    "https://kiteledger.de/ratgeber/pflichtangaben-e-rechnung",
    "https://kiteledger.de/ratgeber/rechnung-mit-word-erstellen",
    "https://kiteledger.de/ratgeber/e-rechnung-handwerk-ohne-software",
    "https://kiteledger.de/ratgeber/was-ist-eine-e-rechnung",
    "https://kiteledger.de/zugferd-rechnung-erstellen",
    "https://kiteledger.de/leitweg-id",
    "https://kiteledger.de/e-rechnung-pruefen",
    "https://kiteledger.de/xrechnung-erstellen",
    "https://kiteledger.de/pdf-rechnung-in-e-rechnung-umwandeln",
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    r = urllib.request.urlopen(req, timeout=20)
    return r.read().decode('utf-8', 'replace')

def clean(html):
    html = re.sub(r'<script\b.*?</script>', ' ', html, flags=re.I|re.S)
    html = re.sub(r'<style\b.*?</style>', ' ', html, flags=re.I|re.S)
    # keep headings and paragraphs/li
    blocks = []
    for m in re.finditer(r'<(h1|h2|h3|p|li|a)\b[^>]*>(.*?)</\1>', html, flags=re.I|re.S):
        tag = m.group(1).lower()
        text = re.sub(r'<[^>]+>', ' ', m.group(2))
        text = unescape(re.sub(r'\s+', ' ', text)).strip()
        if text:
            href = ''
            if tag == 'a':
                hm = re.search(r'href=["\']([^"\']+)["\']', m.group(0), flags=re.I)
                href = hm.group(1) if hm else ''
            blocks.append({'tag':tag,'text':text,'href':href})
    return blocks

out = {}
for u in URLS:
    try:
        html = fetch(u)
        blocks = clean(html)
        out[u] = blocks
        print('ok', u, len(blocks))
    except Exception as e:
        print('err', u, e)
        out[u] = []

open(r'C:\Users\Administrator\Desktop\Work\X\social-autopilot\build\link_scan.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False))
print('saved')
