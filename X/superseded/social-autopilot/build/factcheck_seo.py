from pathlib import Path
import re

checks = {
"qwen-jobs/out-seo-e-rechnung-mit-word-erstellen.md": (
"NOT READY", 
"- CUT OFF (338 Wörter, endet bei 'Ab 1.1.').\n- Fehlt: vollständiger Fristen-Abschnitt, FAQ, Schluss-Hinweiszeile '*Hinweis: keine Steuer- oder Rechtsberatung.*' am Ende.\n- Enthält Crew-Header ('## 1) Korrigierter Endtext') und alte DRAFT-Zeile doppelt; vor Nutzung bereinigen.\n- Fakten im vorhandenen Teil wirken konsistent (ZUGFeRD EN 16931/COMFORT, XRechnung optional mit Leitweg-ID, 3/Monat kostenlos ohne Registrierung), aber Text ist unvollständig/zu kurz.\n- Nicht senden/veröffentlichen; Claude rerunt Crew-Draft."
),
"qwen-jobs/out-seo-e-rechnung-konverter-kostenlos.md": (
"NEEDS FIX",
"- Fakten geprüft gegen product-facts.md: 3 Konvertierungen/Monat ohne Registrierung, ZUGFeRD EN 16931 (COMFORT), XRechnung-Profil mit Leitweg-ID optional, Prüfbericht (XSD/Schematron/Summenabgleich), keine PDF/A-3-Konformitätsprüfung, DATEV-CSV SKR03/04 auch im Free-Plan, Preise/Pläne korrekt, Gast 60 Min / Konto 30 Tage korrekt.\n- Form/Umfang: nur 444 Wörter, für Batch-6-SEO zu kurz (Ziel >=600). FAQ vorhanden, Disclaimer vorhanden.\n- Kleine redaktionelle Punkte: Du-Ansprache gemischt; CTA/Keyword-Abschnitt könnte ausgebaut werden.\n- Nicht senden ohne Claude-Freigabe."
),
"qwen-jobs/out-seo-e-rechnung-und-datev.md": (
"NEEDS FIX",
"- Fakten geprüft: DATEV-CSV (SKR03/04) auch im kostenlosen Plan stimmt; ZUGFeRD EN 16931 (COMFORT), XRechnung optional mit Leitweg-ID, 3/Monat kostenlos ohne Registrierung, Prüfbericht XSD/Schematron/Summenabgleich, Preise implizit nicht genannt aber keine falschen Preise, Aufbewahrung 8 Jahre §147 AO/§14b UStG korrekt, Fristen 2025/2027/2028 korrekt, Kleinunternehmer §19 ausgenommen korrekt.\n- Form/Umfang: 506 Wörter, zu kurz für Batch-6-SEO (Ziel >=600). FAQ/Disclaimer vorhanden.\n- Ergänzen: klare Preis-/Plan-Zeile (faktenbasiert) und ggf. Hinweis Gast 60 Min/Konto 30 Tage nur wenn relevant.\n- Nicht senden ohne Claude-Freigabe."
),
"qwen-jobs/out-seo-e-rechnung-handwerk.md": (
"NEEDS FIX",
"- Fakten geprüft: Empfangspflicht seit 1.1.2025, Ausstellung 2027 >800.000 € Vorjahresumsatz / 2028 alle im inländischen B2B, Kleinunternehmer §19 ausgenommen aber empfangspflichtig, ZUGFeRD/XRechnung gültig ab EN 16931 (COMFORT) / MINIMUM+BASIC-WL nicht ausreichend, Ablauf/Datenfelder/Prüfbericht korrekt, keine PDF/A-3-Konformitätsprüfung korrekt, 3 kostenlos/Monat ohne Registrierung, DATEV-CSV SKR03/04 auch kostenlos, Preise korrekt, Aufbewahrung 8 Jahre §147 AO/§14b UStG korrekt.\n- Form/Umfang: 508 Wörter, zu kurz (Ziel >=600). FAQ/Disclaimer vorhanden.\n- Ergänzen: konkretes Handwerksbeispiel/mehr Praxis-Abschnitte, aber keine erfundenen Zahlen/Kunden.\n- Nicht senden ohne Claude-Freigabe."
),
"qwen-jobs/out-seo-e-rechnung-mit-excel-erstellen.md": (
"READY",
"- Fakten geprüft: Excel/XLSX/PDF-aus-Excel ist keine E-Rechnung; EN 16931 / §14 UStG Einordnung passend; ZUGFeRD ab EN 16931 (COMFORT) / XRechnung gültig, MINIMUM+BASIC-WL nicht ausreichend; Fristen 2025 Empfang, 2027 >800.000 € Vorjahresumsatz, bis Ende 2027 unter Grenze Papier/PDF mit Zustimmung, 2028 alle; Kleinunternehmer §19 ausgenommen; KiteLedger-Ablauf/Datenfelder/Prüfbericht korrekt; keine PDF/A-3-Konformitätsprüfung; 3/Monat kostenlos ohne Registrierung; Preise/Pläne korrekt ohne Auto-Verlängerung; Aufbewahrung 8 Jahre §147 AO/§14b UStG.\n- Form: 761 Wörter, Disclaimer vorhanden, Meta vorhanden.\n- Redaktionell klein: könnte Meta-Description auf ~155 Zeichen gekürzt werden; Inhaltlich ok für Claude-Review."
),
}

root = Path(r'C:\Users\Administrator\Desktop\Work\X')
for path, (status, notes) in checks.items():
    p=root/path
    text=p.read_text(encoding='utf-8')
    text=re.sub(r'<!-- FACT-CHECK.*?-->\n?', '', text, flags=re.S)
    block=f"<!-- FACT-CHECK {status} (OpenCode, 2026-12-15):\n{notes}\n-->\n"
    p.write_text(block+text.lstrip('\ufeff'), encoding='utf-8')
    print(status, p.name)
