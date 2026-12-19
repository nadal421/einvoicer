import json

p = r'C:\Users\Administrator\Desktop\Work\X\social-autopilot\build\posts.json'
posts = json.load(open(p, encoding='utf-8'))
for post in posts:
    post['bullets'] = [
        b.replace('Ausstellen Pflicht', 'Ausstellungspflicht')
         .replace('800.000 € Umsatz', '800.000 € Vorjahresumsatz')
        for b in post['bullets']
    ]
    for k in ('instagram', 'linkedin', 'tiktok'):
        post[k] = (post[k]
            .replace('Ausstellen Pflicht', 'Ausstellungspflicht')
            .replace('800.000 € Umsatz', '800.000 € Vorjahresumsatz')
            .replace('wird das Ausstellen für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B verpflichtend, ab 1. Januar 2028 für alle.', 'gilt die Ausstellungspflicht für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B, ab 1. Januar 2028 für alle.')
            .replace('wird das Ausstellen für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B verpflichtend, ab 1. Januar 2028 für alle', 'gilt die Ausstellungspflicht für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B, ab 1. Januar 2028 für alle')
            .replace('Ausstellen: von der E-Rechnungspflicht ausgenommen.', 'Ausstellung: für Kleinunternehmer nach § 19 UStG ausgenommen.')
            .replace('Ausstellen: Kleinunternehmer nach § 19 UStG sind ausgenommen.', 'Ausstellung: Kleinunternehmer nach § 19 UStG sind ausgenommen.')
            .replace('2027: Ausstellen bei > 800.000 € Vorjahresumsatz', '2027: Ausstellungspflicht bei > 800.000 € Vorjahresumsatz')
            .replace('2028: Ausstellen für alle', '2028: Ausstellungspflicht für alle')
            )
    if post['date'] == '2026-12-15':
        post['bullets'][0] = 'Ab 2027: Ausstellungspflicht bei > 800.000 € Vorjahresumsatz (inländisches B2B).'
        post['bullets'][1] = 'Ab 2028: Ausstellungspflicht für alle im inländischen B2B.'
    if post['date'] == '2026-12-22':
        post['bullets'][1] = 'Ab 1.1.2027: Ausstellungspflicht bei > 800.000 € Vorjahresumsatz (inländisches B2B).'
        post['bullets'][2] = 'Ab 1.1.2028: Ausstellungspflicht für alle im inländischen B2B.'
        post['linkedin'] = post['linkedin'].replace('Ausstellpflicht für Unternehmen', 'Ausstellungspflicht für Unternehmen')
open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(posts, ensure_ascii=False, indent=2) + '\n')
print('ok')
