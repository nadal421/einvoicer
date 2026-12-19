import json

p = r'C:\Users\Administrator\Desktop\Work\X\social-autopilot\build\posts.json'
posts = json.load(open(p, encoding='utf-8'))

# Update existing 15/19/21 with tighter copy + tips
for post in posts:
    post.setdefault('tip', 'Tipp: Erst prüfen, ob du nur empfangen oder auch ausstellen musst.')
    post.setdefault('status', 'ready')
    if post['date'] == '2026-12-15':
        post['bullets'] = [
            'Ab 2027: Ausstellungspflicht bei > 800.000 € Vorjahresumsatz (inländisches B2B).',
            'Ab 2028: Ausstellungspflicht für alle im inländischen B2B.',
            'Empfangen müssen alle Unternehmen schon seit 1.1.2025.',
            'PDF hochladen → prüfen → ZUGFeRD mit Prüfbericht laden.',
        ]
        post['tip'] = 'Tipp: Starte mit einer bestehenden PDF-Rechnung – kein Softwarewechsel nötig.'
        post['status'] = 'ready'
    if post['date'] == '2026-12-19':
        post['bullets'] = [
            'Ausstellung: für Kleinunternehmer nach § 19 UStG ausgenommen.',
            'Empfang: seit 1.1.2025 Pflicht – E-Mail-Postfach reicht.',
            'Aufbewahrung: 8 Jahre im Originalformat (§ 147 AO, § 14b UStG).',
            'Freiwillig: PDF hochladen → ZUGFeRD laden (3×/Monat gratis).',
        ]
        post['tip'] = 'Tipp: Empfang und Ausstellung sind zwei verschiedene Pflichten.'
        post['status'] = 'ready'
    if post['date'] == '2026-12-21':
        post['bullets'] = [
            'Empfangspflicht seit 1.1.2025 – gilt für alle Unternehmen.',
            'Ein E-Mail-Postfach reicht für den Empfang.',
            'Aufbewahrung: 8 Jahre im Originalformat (§ 147 AO, § 14b UStG).',
            'Ausstellung: ab 2027 (> 800.000 €) bzw. 2028 (alle, B2B).',
        ]
        post['tip'] = 'Tipp: E-Rechnungen immer im Originalformat aufbewahren, nicht nur als Ausdruck.'
        post['status'] = 'ready'
    if post['date'] == '2026-12-16':
        post['tip'] = 'Tipp: Die PDF aus Word/Excel ist der Start – die XML-Daten machen die E-Rechnung.'
    if post['date'] == '2026-12-17':
        post['tip'] = 'Tipp: Für die meisten Freiberufler ist ZUGFeRD der einfachere Einstieg.'
    if post['date'] == '2026-12-18':
        post['tip'] = 'Tipp: Prüf den Prüfbericht vor dem Versand – nicht erst beim Empfänger.'
    if post['date'] == '2026-12-20':
        post['tip'] = 'Tipp: DATEV-CSV (SKR03/SKR04) kannst du auch im kostenlosen Plan exportieren.'
    if post['date'] == '2026-12-22':
        post['tip'] = 'Tipp: Prüfe deinen Vorjahresumsatz – er entscheidet über den Start 2027 oder 2028.'

# Replace 23-26 with new topics
new_23_26 = [
  {
    "folder": "2026-12-23_leitweg-id-b2g",
    "date": "2026-12-23",
    "topic": "leitweg-id-b2g",
    "eyebrow": "B2G / XRECHNUNG",
    "headline": "Leitweg-ID:\nwann brauchst du sie?",
    "sub": "Wenn du an Behörden rechnest, braucht die XRechnung oft eine Leitweg-ID.",
    "bullets": [
      "Leitweg-ID = Routing-Adresse für Rechnungen an öffentliche Auftraggeber.",
      "Sie wird vom öffentlichen Auftraggeber vergeben.",
      "Bei B2G-Rechnungen wird sie in der XRechnung angegeben.",
      "KiteLedger: XRechnung-Profil mit Leitweg-ID möglich."
    ],
    "facts": [
      "KiteLedger supports XRechnung profile with Leitweg-ID (optional)",
      "XRechnung is pure XML; used for B2G and also valid B2B format",
      "No invented claims about specific authorities"
    ],
    "tip": "Tipp: Frag den Auftraggeber nach der Leitweg-ID, bevor du die Rechnung sendest.",
    "status": "ready",
    "instagram": "Leitweg-ID – wann brauchst du sie?\n\nWenn du eine Rechnung an eine Behörde stellst (B2G), braucht die XRechnung meist eine Leitweg-ID. Das ist die Routing-Adresse, damit die Rechnung beim richtigen Empfänger landet.\n\nWichtig:\n✅ Die Leitweg-ID bekommst du vom öffentlichen Auftraggeber\n✅ Sie wird in der XRechnung eingetragen\n\nMit KiteLedger kannst du deine PDF-Rechnung auch als XRechnung mit Leitweg-ID erstellen.\n\nLink in der Bio: kiteledger.de\n\n#ERechnung #XRechnung #LeitwegID #Freiberufler #Selbstständig #Buchhaltung",
    "linkedin": "Leitweg-ID: Wann brauchst du sie?\n\nWenn du Rechnungen an öffentliche Auftraggeber stellst (B2G), wird für die XRechnung in der Regel eine Leitweg-ID benötigt. Sie dient als Routing-Adresse und wird vom öffentlichen Auftraggeber vergeben.\n\nPraktisch heißt das: Leitweg-ID vor dem Rechnungsversand beim Auftraggeber erfragen und in der XRechnung angeben.\n\nKiteLedger kann aus deiner PDF-Rechnung eine XRechnung mit Leitweg-ID erzeugen (optional auch ZUGFeRD EN 16931). 3 Konvertierungen pro Kalendermonat kostenlos.\n\nhttps://kiteledger.de\n\n#ERechnung #XRechnung #LeitwegID #Freiberufler #Kleinunternehmen",
    "tiktok": "Rechnung an eine Behörde? Dann brauchst du oft eine Leitweg-ID für die XRechnung. Hol sie dir beim Auftraggeber. Link im Profil. #ERechnung #XRechnung #LeitwegID #Freelancer #Buchhaltung"
  },
  {
    "folder": "2026-12-24_e-rechnung-handwerk",
    "date": "2026-12-24",
    "topic": "e-rechnung-handwerk",
    "eyebrow": "HANDWERK",
    "headline": "E-Rechnung\nim Handwerk.",
    "sub": "Auch Handwerksbetriebe müssen E-Rechnungen empfangen und bald ausstellen.",
    "bullets": [
      "Seit 1.1.2025: E-Rechnungen empfangen können (alle Unternehmen).",
      "Ab 2027/2028: Ausstellungspflicht im inländischen B2B (je nach Umsatz).",
      "Rechnungen aus Word/Excel? Als PDF hochladen und umwandeln.",
      "KiteLedger: ZUGFeRD (EN 16931) + Prüfbericht, 3×/Monat gratis."
    ],
    "facts": [
      "Receiving required since 2025-01-01 for all businesses",
      "Issuing 2027 for >800k prior-year turnover domestic B2B; 2028 all domestic B2B",
      "KiteLedger converts PDF to ZUGFeRD EN16931 (COMFORT), 3 free/month, no registration",
      "Target includes Handwerk"
    ],
    "tip": "Tipp: Prüfe jetzt, ob dein Betrieb 2027 oder erst 2028 ausstellen muss.",
    "status": "ready",
    "instagram": "E-Rechnung im Handwerk – was gilt?\n\nSeit 1.1.2025 müssen auch Handwerksbetriebe E-Rechnungen empfangen können. Ein E-Mail-Postfach reicht.\n\nFürs Ausstellen im inländischen B2B gilt:\n• ab 2027 bei > 800.000 € Vorjahresumsatz\n• ab 2028 für alle\n\nWenn du deine Rechnungen in Word oder Excel schreibst: PDF hochladen, Daten prüfen, ZUGFeRD-PDF mit Prüfbericht herunterladen. 3× pro Monat kostenlos.\n\nLink in der Bio: kiteledger.de\n\n#ERechnung #Handwerk #ZUGFeRD #Kleinunternehmen #Selbstständig #Buchhaltung #Rechnung",
    "linkedin": "E-Rechnung im Handwerk: kurz eingeordnet\n\nSeit 1. Januar 2025 müssen auch Handwerksbetriebe E-Rechnungen empfangen können. Für das Ausstellen im inländischen B2B gilt: ab 2027 für Unternehmen mit mehr als 800.000 € Vorjahresumsatz, ab 2028 für alle.\n\nWer weiter in Word oder Excel schreibt, kann bestehende PDF-Rechnungen mit KiteLedger in ZUGFeRD (EN 16931) umwandeln – inklusive Prüfbericht (XSD, Schematron, Summenabgleich).\n\n3 Konvertierungen pro Kalendermonat kostenlos, ohne Registrierung.\n\nhttps://kiteledger.de\n\n#ERechnung #Handwerk #ZUGFeRD #Kleinunternehmen #Buchhaltung",
    "tiktok": "Handwerk & E-Rechnung: Empfangen seit 2025 Pflicht. Ausstellen ab 2027/2028 je nach Umsatz. Link im Profil. #ERechnung #Handwerk #ZUGFeRD #Selbstständig #Buchhaltung"
  },
  {
    "folder": "2026-12-25_kleinbetragsrechnung-250",
    "date": "2026-12-25",
    "topic": "kleinbetragsrechnung-250",
    "eyebrow": "AUSNAHME",
    "headline": "Kleinbetrags-\nrechnung bis 250 €.",
    "sub": "Auch bei kleinen Beträgen lohnt sich ein Blick auf die E-Rechnungsregeln.",
    "bullets": [
      "Kleinbetragsrechnungen bis 250 € sind eine Ausnahme bei der Ausstellungspflicht.",
      "Die Empfangspflicht seit 1.1.2025 gilt trotzdem für Unternehmen.",
      "Andere Ausnahmen: B2C, Fahrausweise, § 19 UStG (Ausstellung).",
      "Wenn du umstellst: KiteLedger macht aus PDF eine ZUGFeRD-E-Rechnung."
    ],
    "facts": [
      "Small-amount invoices up to 250 EUR are an exception to issuing obligation (per product/roadmap rules context)",
      "Receiving required since 2025-01-01 for all businesses",
      "B2C and §19 UStG issuing exempt; tickets excluded",
      "KiteLedger converts PDF to ZUGFeRD EN16931; 3 free/month"
    ],
    "tip": "Tipp: Prüfe pro Rechnung, ob wirklich eine Ausnahme greift – nicht pauschal.",
    "status": "ready",
    "instagram": "Kleinbetragsrechnung bis 250 € – was gilt?\n\nKleinbetragsrechnungen bis 250 € sind bei der E-Rechnungspflicht eine Ausnahme bei der Ausstellung.\n\nAber: Die Empfangspflicht seit 1.1.2025 gilt trotzdem für Unternehmen.\n\nWeitere Ausnahmen beim Ausstellen: B2C, Fahrausweise, Kleinunternehmer nach § 19 UStG.\n\nWenn du trotzdem digital umstellen willst: KiteLedger wandelt deine PDF in eine ZUGFeRD-E-Rechnung um (3×/Monat gratis).\n\nLink in der Bio: kiteledger.de\n\n#ERechnung #Kleinunternehmer #Freiberufler #ZUGFeRD #Buchhaltung #Selbstständig",
    "linkedin": "Kleinbetragsrechnungen bis 250 € und die E-Rechnung\n\nKleinbetragsrechnungen bis 250 € sind eine Ausnahme bei der Ausstellungspflicht im B2B. Die Empfangspflicht seit 1. Januar 2025 gilt davon unabhängig für Unternehmen.\n\nWeitere Ausnahmen beim Ausstellen: B2C-Rechnungen, Fahrausweise und Kleinunternehmer nach § 19 UStG.\n\nWenn du freiwillig auf ZUGFeRD umstellen willst: KiteLedger wandelt bestehende PDF-Rechnungen in ZUGFeRD (EN 16931) um – mit Prüfbericht, 3 Konvertierungen pro Kalendermonat kostenlos.\n\nhttps://kiteledger.de\n\n#ERechnung #ZUGFeRD #Kleinunternehmen #Freiberufler #Buchhaltung",
    "tiktok": "Kleinbetragsrechnung unter 250 €? Kann eine Ausnahme sein. Empfangspflicht gilt trotzdem. Link im Profil. #ERechnung #Freelancer #Buchhaltung #ZUGFeRD #Selbstständig"
  },
  {
    "folder": "2026-12-26_was-im-pruefbericht-steht",
    "date": "2026-12-26",
    "topic": "was-im-pruefbericht-steht",
    "eyebrow": "PRÜFBERICHT",
    "headline": "Was im Prüfbericht\nwirklich steht.",
    "sub": "Der Prüfbericht zeigt, ob die E-Rechnung technisch passt – vor dem Versand.",
    "bullets": [
      "XSD: Ist die XML-Struktur korrekt aufgebaut?",
      "Schematron: Sind die Geschäftsregeln erfüllt?",
      "Summenabgleich: Stimmen Netto, Steuer und Brutto?",
      "KiteLedger zeigt den Prüfbericht vor dem Download an."
    ],
    "facts": [
      "KiteLedger validates XML against XSD and Schematron before download, plus sum check",
      "Validation result shown as report",
      "No independent PDF/A-3 conformity check claimed"
    ],
    "tip": "Tipp: Ein sauberer Prüfbericht spart Rückfragen beim Empfänger.",
    "status": "ready",
    "instagram": "Was steht im Prüfbericht einer E-Rechnung?\n\nBevor du eine ZUGFeRD-E-Rechnung verschickst, solltest du die Technik prüfen.\n\nKiteLedger prüft:\n✅ XSD – stimmt die XML-Struktur?\n✅ Schematron – sind die Geschäftsregeln erfüllt?\n✅ Summenabgleich – stimmen Netto, Steuer, Brutto?\n\nDas Ergebnis siehst du als Prüfbericht vor dem Download.\n\nLink in der Bio: kiteledger.de\n\n#ERechnung #ZUGFeRD #Buchhaltung #Freiberufler #Selbstständig #Rechnung",
    "linkedin": "Was im Prüfbericht einer E-Rechnung wirklich steht\n\nEine E-Rechnung muss technisch passen. KiteLedger prüft vor dem Download:\n• XSD: Ist die XML-Struktur korrekt?\n• Schematron: Sind die Geschäftsregeln erfüllt?\n• Summenabgleich: Stimmen Netto, Steuer und Brutto?\n\nDas Ergebnis wird als Prüfbericht angezeigt. Eine unabhängige PDF/A-3-Konformitätsprüfung bietet KiteLedger nicht.\n\nhttps://kiteledger.de\n\n#ERechnung #ZUGFeRD #EN16931 #Buchhaltung #Freiberufler",
    "tiktok": "Was prüft der E-Rechnungs-Prüfbericht? XSD, Schematron, Summen. Kurz erklärt. Link im Profil. #ERechnung #ZUGFeRD #Buchhaltung #Freelancer #Selbstständig"
  }
]

# replace by date
by_date = {p['date']: p for p in posts}
for np in new_23_26:
    by_date[np['date']] = np

# keep only 2026-12-15..2026-12-26 in order
out = [by_date[d] for d in sorted(by_date.keys()) if d >= '2026-12-15' and d <= '2026-12-26']
open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
print('ok', len(out))
