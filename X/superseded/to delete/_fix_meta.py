import json, pathlib

meta = json.load(open(r'C:\Users\kokic\Desktop\Work\X\website-scan-2026-12-15-meta.json','r',encoding='utf-8'))

rows = []
for url, v in meta.items():
    t=v['title']; d=v['desc']
    tl=len(t); dl=len(d)
    if tl>60 or dl>155:
        rows.append({'url':url,'title':t,'tl':tl,'desc':d,'dl':dl})
rows.sort(key=lambda r:r['url'])

proposals = {
'https://kiteledger.de/datenschutz': {
 'new_title':'Datenschutzerklärung – KiteLedger',
 'new_desc':'Wie KiteLedger personenbezogene Daten beim PDF-Upload, bei der Prüfung und beim Download verarbeitet. Informationen nach DSGVO.'},
'https://kiteledger.de/e-rechnung-erstellen': {
 'new_title':'E-Rechnung erstellen aus PDF – KiteLedger',
 'new_desc':'PDF hochladen, Daten prüfen, ZUGFeRD- oder XRechnung herunterladen. 3 Konvertierungen pro Monat kostenlos, ohne Registrierung, mit Prüfbericht.'},
'https://kiteledger.de/e-rechnung-fuer-freiberufler': {
 'new_title':'E-Rechnung für Freiberufler – KiteLedger',
 'new_desc':'Was Freiberufler zur E-Rechnung wissen müssen: empfangen ab 2025, ausstellen nach B2B-Fristen. PDF per KiteLedger in ZUGFeRD umwandeln.'},
'https://kiteledger.de/e-rechnung-fuer-kleinunternehmen': {
 'new_title':'E-Rechnung für Kleinunternehmen – KiteLedger',
 'new_desc':'Kleinunternehmen müssen E-Rechnungen empfangen können. Ausstellen ist nach § 19 UStG ausgenommen. PDF mit KiteLedger in ZUGFeRD umwandeln.'},
'https://kiteledger.de/e-rechnung-pflicht-2027': {
 'new_title':'E-Rechnung Pflicht 2027 – KiteLedger',
 'new_desc':'Ab 2027/2028 wird die E-Rechnung im B2B schrittweise Pflicht. Zeitplan, Ausnahmen und wie du deine PDF-Rechnung in ZUGFeRD umwandelst.'},
'https://kiteledger.de/e-rechnung-pruefen': {
 'new_title':'E-Rechnung prüfen – kostenloser Validator | KiteLedger',
 'new_desc':'ZUGFeRD, Factur-X oder XRechnung hochladen und Format, Pflichtfelder und Schematron-Regeln kostenlos prüfen. Ergebnis als Prüfbericht.'},
'https://kiteledger.de/leitweg-id': {
 'new_title':'Leitweg-ID finden & prüfen – KiteLedger',
 'new_desc':'Was die Leitweg-ID ist, wer sie braucht und wie du sie für XRechnungen an öffentliche Auftraggeber findest und prüfst.'},
'https://kiteledger.de/en/leitweg-id': {
 'new_title':'Find & check a Leitweg-ID – KiteLedger',
 'new_desc':'What a Leitweg ID is, who needs it, and how to find and validate it for XRechnung invoices to German public authorities.'},
'https://kiteledger.de/pdf-rechnung-in-e-rechnung-umwandeln': {
 'new_title':'PDF in E-Rechnung umwandeln – KiteLedger',
 'new_desc':'PDF-Rechnung in ZUGFeRD oder XRechnung umwandeln. 3 pro Monat kostenlos, ohne Registrierung. Mit technischem Prüfbericht (XSD + Schematron).'},
'https://kiteledger.de/ratgeber/e-rechnung-archivieren': {
 'new_title':'E-Rechnung archivieren – GoBD-konform | KiteLedger',
 'new_desc':'E-Rechnungen 8 Jahre im Originalformat aufbewahren (§ 147 AO, § 14b UStG). Was das für ZUGFeRD und XRechnung bedeutet.'},
'https://kiteledger.de/en/guides/archive-e-invoices': {
 'new_title':'Archive e-invoices (GoBD) – KiteLedger',
 'new_desc':'Keep e-invoices for 8 years in the original format (§ 147 AO, § 14b UStG). What that means for ZUGFeRD and XRechnung.'},
'https://kiteledger.de/ratgeber/e-rechnung-empfangen': {
 'new_title':'E-Rechnung empfangen ab 2025 – KiteLedger',
 'new_desc':'Seit 1.1.2025 müssen Unternehmen E-Rechnungen empfangen können. Was das bedeutet und wie du dich mit einem E-Mail-Postfach vorbereitest.'},
'https://kiteledger.de/en/guides/receive-e-invoices': {
 'new_title':'Receive e-invoices from 2025 – KiteLedger',
 'new_desc':'Since 1 Jan 2025 businesses must be able to receive e-invoices. What that means and how an email inbox is enough to get ready.'},
'https://kiteledger.de/ratgeber/e-rechnung-handwerk': {
 'new_title':'E-Rechnung im Handwerk – KiteLedger',
 'new_desc':'Was Handwerksbetriebe zur E-Rechnungspflicht wissen müssen: Zeitplan, Formate und wie PDF-Rechnungen zu ZUGFeRD werden.'},
'https://kiteledger.de/en/guides/e-invoicing-trades': {
 'new_title':'E-invoicing for trades – KiteLedger',
 'new_desc':'What trade businesses need to know about e-invoicing in Germany: timeline, formats, and how to turn PDFs into ZUGFeRD.'},
'https://kiteledger.de/ratgeber/zugferd-oder-xrechnung': {
 'new_title':'ZUGFeRD oder XRechnung? – KiteLedger',
 'new_desc':'ZUGFeRD ist PDF plus eingebettetes XML, XRechnung ist reine XML-Datei. Welches Format wann passt und was für die Pflicht gilt.'},
'https://kiteledger.de/en/guides/zugferd-vs-xrechnung': {
 'new_title':'ZUGFeRD vs. XRechnung – KiteLedger',
 'new_desc':'ZUGFeRD is a PDF with embedded XML; XRechnung is pure XML. Which format fits when and what counts for the German e-invoicing obligation.'},
'https://kiteledger.de/zugferd-rechnung-pruefen': {
 'new_title':'ZUGFeRD-Rechnung prüfen – KiteLedger',
 'new_desc':'ZUGFeRD/Factur-X hochladen und Profil, Pflichtfelder und Summen prüfen. Kostenloser Prüfbericht, ohne Registrierung.'},
}

lines = []
lines.append('<!-- DRAFT for batch 6, needs Claude check -->')
lines.append('')
lines.append('# Meta-Polish (Batch 6) – Titel & Beschreibungen')
lines.append('')
lines.append('Quelle der Fakten: `qwen-jobs/product-facts.md` und `MARKETING-SYSTEM.md`. Keine erfundenen Zahlen/Kunden/Zertifikate. Keine Behauptung „Daten bleiben in der EU“. „GoBD-konform“ nur zusammen mit § 147 AO / § 14b UStG.')
lines.append('')
lines.append('Alte Werte live gelesen am 2026-12-15 per urllib aus dem HTML der jeweiligen Seite (siehe `website-scan-2026-12-15-meta.json`).')
lines.append('')
lines.append('## Seiten mit Titel > 60 oder Description > 155 (live)')
lines.append('')
lines.append('| URL | Titel alt (live) | L | Titel neu | L | Beschreibung alt (live) | L | Beschreibung neu | L |')
lines.append('|---|---|---:|---|---:|---|---:|---|---:|')
for r in rows:
    url=r['url']
    p=proposals.get(url)
    if p is None:
        new_t='(404 – nicht in Sitemap aufnehmen / prüfen)'
        new_d='(Seite nicht erreichbar; kein Meta-Vorschlag.)'
    else:
        new_t=p['new_title']
        new_d=p['new_desc']
    def esc(s): return s.replace('|','\\|').replace('\n',' ').strip()
    lines.append(f"| {url} | {esc(r['title'])} | {r['tl']} | {esc(new_t)} | {len(new_t)} | {esc(r['desc'])} | {r['dl']} | {esc(new_d)} | {len(new_d)} |")

lines.append('')
lines.append('## Hinweise')
lines.append('- `/en/convert-pdf-to-e-invoice` liefert 404 (nicht in Sitemap, aber als Ziel genannt) – nur prüfen, kein Meta nötig.')
lines.append('- EN-Seiten: nur sprachlich angepasst, gleiche Fakten. Keine neuen Rechtsbehauptungen.')
lines.append('- Vorschläge für Titel/Description halten sich an ≤60 / ≤155 Zeichen.')

out = pathlib.Path(r'C:\Users\kokic\Desktop\Work\X\qwen-jobs\out-meta-polish.md')
out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('written', len(rows), 'rows')
text=out.read_text('utf-8')
# self-check
sus = []
for i,c in enumerate(text):
    if c == '?':
        # allow ? only in normal places? better flag letter?letter
        ctx = text[max(0,i-10):i+10]
        sus.append(ctx)
print('qmarks_total', text.count('?'))
# flag letter?letter
import re
bad=re.findall(r'[A-Za-zÄÖÜäöüß]\?[A-Za-zÄÖÜäöüß]', text)
print('letter_q_letter', bad)
