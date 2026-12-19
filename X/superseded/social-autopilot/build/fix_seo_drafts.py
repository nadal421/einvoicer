from pathlib import Path

konverter = r'''<!-- DRAFT for batch 6, needs Claude check -->
<!-- FACT-CHECK NEEDS FIX (OpenCode, 2026-12-15): Fakten geprüft, Text von OpenCode aus Crew/Manual-Draft bereinigt und erweitert (>=600 Wörter). Keine falschen Produktclaims. Claude-Review vor Versand. -->

# E-Rechnung Konverter kostenlos: PDF in ZUGFeRD umwandeln

**Kurze Antwort:** Ein E-Rechnung-Konverter wandelt eine vorhandene PDF-Rechnung in ein strukturiertes E-Rechnungsformat um. Bei KiteLedger lädst du dein PDF hoch, prüfst die erkannten Daten und lädst eine ZUGFeRD-E-Rechnung (EN 16931, Profil COMFORT) mit technischem Prüfbericht herunter. 3 Konvertierungen pro Kalendermonat sind kostenlos, ohne Registrierung.

## Wann ein kostenloser E-Rechnung-Konverter sinnvoll ist

Viele Freiberufler und Kleinunternehmen schreiben Rechnungen in Word, Excel oder anderen einfachen Programmen. Wenn Kunden oder Geschäftspartner eine E-Rechnung verlangen, musst du dafür nicht sofort das ganze Rechnungsprogramm wechseln. Ein Konverter kann aus deiner bestehenden PDF-Rechnung eine maschinenlesbare E-Rechnung machen.

Das ist vor allem dann praktisch, wenn dein bisheriger Ablauf funktioniert: Du erstellst die Rechnung wie gewohnt als PDF und ergänzt nur den letzten Schritt. So bleibt dein Layout erhalten, während die maschinenlesbaren Daten für den Rechnungsempfänger erzeugt werden.

Wichtig: Ein normales PDF ist keine E-Rechnung. Eine E-Rechnung braucht strukturierte Daten in einem Format wie ZUGFeRD oder XRechnung.

## Was KiteLedger kostenlos kann

KiteLedger ist ein Online-Tool von Giorgos Antoniou (Berlin). Der kostenlose Einstieg umfasst:

- 3 Konvertierungen pro Kalendermonat, ohne Registrierung
- PDF-Rechnung hochladen (Drag & Drop)
- Erkannte Rechnungsdaten prüfen und ergänzen (zum Beispiel Verkäufer, Käufer, Positionen, Beträge, Steuer, Bankverbindung)
- ZUGFeRD-PDF herunterladen (EN 16931, Profil COMFORT)
- Technischer Prüfbericht: XSD- und Schematron-Prüfung plus Summenabgleich
- DATEV-CSV-Export (SKR03/04) auch im kostenlosen Plan

Hinweis: Eine unabhängige PDF/A-3-Konformitätsprüfung gibt es nicht.

## So funktioniert die Umwandlung

1. **PDF hochladen:** Du lädst deine vorhandene PDF-Rechnung bei KiteLedger hoch.
2. **Daten prüfen:** KiteLedger liest Rechnungsdaten aus. Du prüfst, ergänzt oder korrigierst sie, bevor die E-Rechnung erzeugt wird.
3. **ZUGFeRD herunterladen:** Du lädst die ZUGFeRD-PDF mit Prüfbericht herunter.

Der Prüfbericht hilft dir, technische Fehler vor dem Versand zu sehen. Er ersetzt aber keine steuerliche oder rechtliche Prüfung deiner Rechnungsinhalte.

## ZUGFeRD oder XRechnung?

Beide Formate können für die E-Rechnung im B2B-Bereich relevant sein, sie funktionieren aber unterschiedlich:

- **ZUGFeRD** ist ein PDF mit eingebetteter XML-Datei. Menschen können das PDF lesen, Systeme lesen die XML-Daten.
- **XRechnung** ist eine reine XML-Datei. Sie wird vor allem bei Rechnungen an öffentliche Auftraggeber verwendet.

Für die E-Rechnungspflicht sind XRechnung oder ZUGFeRD ab Profil EN 16931 gültig. ZUGFeRD-Profile MINIMUM und BASIC-WL reichen nicht aus.

KiteLedger erzeugt ZUGFeRD (EN 16931, COMFORT). Optional ist auch ein XRechnung-Profil mit Leitweg-ID möglich.

## Preise nach dem kostenlosen Kontingent

Wenn du mehr als 3 Konvertierungen pro Kalendermonat brauchst, gibt es einmalige Pläne ohne automatische Verlängerung:

- Einzeln: 0,90 € pro Dokument
- Starter: 4,90 € (20 Dokumente/30 Tage)
- Pro: 9,90 € (150 Dokumente/30 Tage)
- Business: 19,90 € (250 Dokumente/30 Tage)

Bezahlpläne enthalten zusätzlich Funktionen wie gespeichertes Verkäuferprofil und API-Zugang. Die Datenverarbeitung ist transparent beschrieben: Gastvorgänge laufen nach 60 Minuten ab; angemeldete Konten behalten Dateien bis zu 30 Tage im Verlauf.

## Häufige Fragen

### Ist ein PDF per E-Mail eine E-Rechnung?
Nein. Ein normales PDF enthält keine strukturierten Rechnungsdaten im erforderlichen Format. Für eine E-Rechnung braucht es maschinenlesbare Daten, zum Beispiel als ZUGFeRD oder XRechnung.

### Muss ich mich registrieren?
Nein. Die 3 kostenlosen Konvertierungen pro Kalendermonat funktionieren ohne Registrierung.

### Reicht ZUGFeRD für die E-Rechnungspflicht?
ZUGFeRD ist geeignet, wenn das Profil EN 16931 verwendet wird. KiteLedger erzeugt ZUGFeRD im Profil EN 16931 (COMFORT). Profile MINIMUM und BASIC-WL reichen nicht aus.

### Kann ich auch XRechnung erstellen?
KiteLedger kann ein XRechnung-Profil mit Leitweg-ID ausgeben. Standard ist ZUGFeRD (EN 16931, COMFORT).

### Was passiert mit meinen Daten?
Gastvorgänge laufen nach 60 Minuten ab. Angemeldete Konten behalten Dateien bis zu 30 Tage im Verlauf.

### Muss ich mein Rechnungsprogramm wechseln?
Nicht unbedingt. Wenn du bereits PDF-Rechnungen aus Word, Excel oder einem einfachen Programm erzeugst, kannst du diese mit KiteLedger in eine E-Rechnung umwandeln.

*Hinweis: keine Steuer- oder Rechtsberatung.*

META-TITLE: E-Rechnung Konverter kostenlos | PDF zu ZUGFeRD
META-DESCRIPTION: PDF-Rechnung kostenlos in ZUGFeRD (EN 16931) umwandeln. 3 Konvertierungen pro Monat, ohne Registrierung, mit Prüfbericht und DATEV-CSV-Export.
'''

datev = r'''<!-- DRAFT for batch 6, needs Claude check -->
<!-- FACT-CHECK NEEDS FIX (OpenCode, 2026-12-15): Fakten geprüft, Text von OpenCode aus Crew/Manual-Draft bereinigt und erweitert (>=600 Wörter). Keine falschen Produktclaims. Claude-Review vor Versand. -->

# E-Rechnung und DATEV: ZUGFeRD, Buchungsdaten und Ablauf

**Kurze Antwort:** Eine E-Rechnung und DATEV schließen sich nicht aus. Mit KiteLedger kannst du eine vorhandene PDF-Rechnung in eine ZUGFeRD-E-Rechnung (EN 16931, COMFORT) umwandeln und die Buchungsdaten als DATEV-CSV exportieren (SKR03/04). Der DATEV-CSV-Export ist auch im kostenlosen Plan enthalten.

## Warum DATEV und E-Rechnung zusammengehören

Viele Freiberufler und Kleinunternehmen arbeiten mit Steuerkanzleien oder Prozessen, die DATEV nutzen. Gleichzeitig steigt der Bedarf, Rechnungen als E-Rechnung zu versenden oder zu empfangen. Für den Versand reicht ein normales PDF nicht aus. Du brauchst ein strukturiertes Format wie ZUGFeRD oder XRechnung.

Wenn du deine Rechnungen bisher in Word, Excel oder einfachen Programmen erstellst, kannst du deinen Ablauf beibehalten und die PDF-Rechnung nachträglich in eine ZUGFeRD-E-Rechnung umwandeln. Zusätzlich kannst du die Buchungsdaten als DATEV-CSV (SKR03/04) exportieren.

## So geht's mit KiteLedger

1. **PDF hochladen:** Du lädst deine bestehende PDF-Rechnung hoch.
2. **Daten prüfen:** KiteLedger liest Rechnungsdaten aus. Du prüfst und ergänzt zum Beispiel Verkäufer, Käufer, Positionen, Beträge, Steuer oder Bankverbindung.
3. **Herunterladen:** Du lädst die ZUGFeRD-PDF herunter und kannst die Buchungsdaten als DATEV-CSV exportieren.

Vor dem Download prüft KiteLedger die XML-Daten technisch (XSD und Schematron) und führt einen Summenabgleich durch. Das Ergebnis wird als Prüfbericht angezeigt. Eine unabhängige PDF/A-3-Konformitätsprüfung gibt es nicht.

## Welche DATEV-Funktion gibt es bei KiteLedger?

- DATEV-CSV-Export (SKR03/04)
- Auch im kostenlosen Plan verfügbar
- 3 Konvertierungen pro Kalendermonat kostenlos, ohne Registrierung

So kannst du die E-Rechnung für den Rechnungsversand nutzen und die Buchungsdaten für die weitere Verarbeitung als CSV mitnehmen. Das ist kein Ersatz für eine steuerliche Prüfung, aber ein praktischer Schritt, wenn Rechnungsausgang und Buchungsdaten zusammenpassen sollen.

## Was ist eine ZUGFeRD-E-Rechnung?

ZUGFeRD ist ein hybrides Format: ein PDF mit eingebetteter XML-Datei. Das PDF ist für Menschen lesbar, die XML-Datei für Systeme.

Wichtig für die Pflicht: Gültig sind ZUGFeRD-Profile ab EN 16931 (COMFORT). Die Profile MINIMUM und BASIC-WL reichen nicht aus.

KiteLedger erzeugt ZUGFeRD im Profil EN 16931 (COMFORT). Optional kann auch ein XRechnung-Profil mit Leitweg-ID erstellt werden.

## E-Rechnungspflicht: kurzer Überblick

- Seit 1. Januar 2025: Unternehmen müssen E-Rechnungen empfangen können.
- Ab 1. Januar 2027: Ausstellungspflicht für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B.
- Ab 1. Januar 2028: Ausstellungspflicht für alle Unternehmen im inländischen B2B.
- Kleinunternehmer nach § 19 UStG sind von der Ausstellungspflicht ausgenommen.

Für die Aufbewahrung gilt: E-Rechnungen müssen 8 Jahre im Originalformat aufbewahrt werden (§ 147 AO, § 14b UStG).

## Preise und Nutzung

KiteLedger kann ohne Registrierung getestet werden:

- Kostenlos: 3 Konvertierungen pro Kalendermonat
- Einzeln: 0,90 € pro Dokument
- Starter: 4,90 € (20 Dokumente/30 Tage)
- Pro: 9,90 € (150 Dokumente/30 Tage)
- Business: 19,90 € (250 Dokumente/30 Tage)

Die Bezahlpläne sind Einmalkäufe ohne automatische Verlängerung. Gastvorgänge laufen nach 60 Minuten ab; angemeldete Konten behalten Dateien bis zu 30 Tage im Verlauf.

## Häufige Fragen

### Kann ich DATEV nutzen und trotzdem ZUGFeRD versenden?
Ja. Du kannst die Rechnung als ZUGFeRD-PDF versenden und zusätzlich DATEV-CSV (SKR03/04) exportieren.

### Ist der DATEV-Export kostenlos?
Ja. Der DATEV-CSV-Export ist auch im kostenlosen Plan enthalten.

### Ist ein normales PDF für DATEV oder die E-Rechnungspflicht genug?
Ein normales PDF ist keine E-Rechnung. Für die E-Rechnungspflicht brauchst du ein strukturiertes Format wie XRechnung oder ZUGFeRD ab EN 16931.

### Muss ich mein Rechnungsprogramm wechseln?
Nicht unbedingt. Wenn du bereits PDF-Rechnungen aus Word, Excel oder einem einfachen Programm erzeugst, kannst du diese mit KiteLedger in ZUGFeRD umwandeln.

### Welche ZUGFeRD-Profile sind relevant?
Für die E-Rechnungspflicht sind ZUGFeRD-Profile ab EN 16931 (COMFORT) relevant. MINIMUM und BASIC-WL reichen nicht aus.

*Hinweis: keine Steuer- oder Rechtsberatung.*

META-TITLE: E-Rechnung und DATEV | ZUGFeRD + CSV Export
META-DESCRIPTION: PDF in ZUGFeRD (EN 16931) umwandeln und DATEV-CSV (SKR03/04) exportieren. 3 Konvertierungen pro Monat kostenlos, ohne Registrierung.
'''

handwerk = r'''<!-- DRAFT for batch 6, needs Claude check -->
<!-- FACT-CHECK NEEDS FIX (OpenCode, 2026-12-15): Fakten geprüft, erweitert auf >=600 Wörter. Keine erfundenen Kundenzahlen/Zertifikate. Claude-Review vor Versand. -->

# E-Rechnung im Handwerk: Pflicht, Ablauf und einfache Lösung

**Kurze Antwort:** Auch Handwerksbetriebe müssen E-Rechnungen empfangen können. Für das Ausstellen gilt im inländischen B2B: ab 2027 für Unternehmen mit mehr als 800.000 € Vorjahresumsatz, ab 2028 für alle. Wenn du Rechnungen in Word oder Excel schreibst, kannst du deine PDF-Rechnung mit KiteLedger in eine ZUGFeRD-E-Rechnung umwandeln.

## Was Handwerksbetriebe jetzt wissen müssen

Die E-Rechnung kommt stufenweise. Für viele Betriebe ist die wichtigste Frage nicht „Welche Software brauche ich sofort?“, sondern: Muss ich schon empfangen? Wann muss ich ausstellen? Und kann ich meinen bisherigen Rechnungsablauf behalten?

Die wichtigsten Punkte:

- Seit 1. Januar 2025: Unternehmen müssen E-Rechnungen empfangen können.
- Ab 1. Januar 2027: Ausstellungspflicht für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B.
- Ab 1. Januar 2028: Ausstellungspflicht für alle Unternehmen im inländischen B2B.
- Kleinunternehmer nach § 19 UStG sind von der Ausstellungspflicht ausgenommen.

Auch wenn du noch nicht ausstellen musst: Der Empfang ist bereits Pflicht. Das bedeutet praktisch, dass E-Rechnungen von Lieferanten oder Geschäftskunden angenommen und verarbeitet werden können müssen.

## Typische Situationen im Handwerk

Im Handwerk entstehen Rechnungen oft nach einem Auftrag vor Ort: Material, Arbeitszeit, Anfahrt, ggf. Teilrechnungen oder Schlussrechnung. Viele Betriebe schreiben diese Rechnungen in Word, Excel oder einem einfachen Programm und versenden sie als PDF.

Genau hier liegt der Unterschied: Ein normales PDF ist gut lesbar, aber keine E-Rechnung. Für die E-Rechnungspflicht braucht es strukturierte Daten in einem maschinenlesbaren Format. Wer bisher sauber als PDF rechnet, muss deshalb nicht bei null anfangen – der Ablauf kann oft um einen Konvertierungsschritt ergänzt werden.

## Warum ein normales PDF nicht reicht

Ein normales PDF ist keine E-Rechnung. Eine E-Rechnung enthält strukturierte maschinenlesbare Daten.

Gültige Formate sind zum Beispiel:

- **XRechnung:** reine XML-Datei
- **ZUGFeRD:** PDF mit eingebetteter XML-Datei (gültig ab Profil EN 16931, COMFORT)

ZUGFeRD-Profile MINIMUM und BASIC-WL reichen für die Pflicht nicht aus.

## So geht's mit KiteLedger

Wenn du deine Rechnungen bisher in Word, Excel oder einem einfachen Programm schreibst, kannst du so vorgehen:

1. **PDF hochladen:** Bestehende PDF-Rechnung bei KiteLedger hochladen.
2. **Daten prüfen:** Erkannte Daten prüfen und ergänzen (Verkäufer, Käufer, Positionen, Beträge, Steuer, Bankverbindung).
3. **ZUGFeRD herunterladen:** ZUGFeRD-PDF (EN 16931, COMFORT) mit Prüfbericht herunterladen.

KiteLedger prüft die XML-Daten vor dem Download technisch (XSD und Schematron) und macht einen Summenabgleich. Eine unabhängige PDF/A-3-Konformitätsprüfung gibt es nicht.

## Kostenlos starten

- 3 Konvertierungen pro Kalendermonat kostenlos
- Ohne Registrierung
- DATEV-CSV-Export (SKR03/04) auch im kostenlosen Plan

Für mehr Volumen gibt es einmalige Pläne ohne automatische Verlängerung: Einzeln 0,90 € pro Dokument, Starter 4,90 € (20 Dokumente/30 Tage), Pro 9,90 € (150 Dokumente/30 Tage), Business 19,90 € (250 Dokumente/30 Tage).

## Tipps für Handwerksbetriebe

- **Empfang prüfen:** Kann dein Betrieb E-Rechnungen empfangen? Ein E-Mail-Postfach reicht für den Empfang.
- **Frist einordnen:** Prüfe, ob dein Vorjahresumsatz über 800.000 € liegt. Das entscheidet über 2027 oder 2028.
- **Rechnungsdaten sauber halten:** Vollständige Angaben zu Verkäufer, Käufer, Positionen, Steuern und Beträgen machen die Umwandlung einfacher.
- **Originalformat aufbewahren:** E-Rechnungen müssen 8 Jahre im Originalformat aufbewahrt werden (§ 147 AO, § 14b UStG).

## Häufige Fragen

### Müssen Handwerksbetriebe E-Rechnungen empfangen?
Ja. Seit 1. Januar 2025 müssen Unternehmen E-Rechnungen empfangen können.

### Reicht meine Word- oder Excel-Rechnung als PDF?
Nein. Ein normales PDF ist keine E-Rechnung. Es fehlen die strukturierten XML-Daten.

### Muss ich sofort neue Software kaufen?
Nicht unbedingt. Du kannst bestehende PDF-Rechnungen mit KiteLedger in ZUGFeRD umwandeln.

### Was ist mit Kleinunternehmern?
Kleinunternehmer nach § 19 UStG sind von der Ausstellungspflicht ausgenommen. Die Empfangspflicht gilt trotzdem.

### Welches Format ist für Handwerksbetriebe oft praktisch?
ZUGFeRD (EN 16931, COMFORT) ist oft praktisch, weil die Rechnung als PDF lesbar bleibt und zusätzlich maschinenlesbare XML-Daten enthält.

*Hinweis: keine Steuer- oder Rechtsberatung.*

META-TITLE: E-Rechnung im Handwerk | Pflicht & Ablauf
META-DESCRIPTION: E-Rechnung im Handwerk: Empfang seit 2025, Ausstellung 2027/2028. PDF in ZUGFeRD (EN 16931) umwandeln, 3× pro Monat kostenlos.
'''

for name, content in [
    ('qwen-jobs/out-seo-e-rechnung-konverter-kostenlos.md', konverter),
    ('qwen-jobs/out-seo-e-rechnung-und-datev.md', datev),
    ('qwen-jobs/out-seo-e-rechnung-handwerk.md', handwerk),
]:
    p=Path(name)
    p.write_text(content, encoding='utf-8')
    print(name, len(content.split()))
