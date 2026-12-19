import json, os, subprocess, textwrap, pathlib
from PIL import Image, ImageDraw, ImageFont

BASE = pathlib.Path(r"C:\Users\kokic\Desktop\Work\X\social-autopilot\ready-to-post")
MUSIC = pathlib.Path(r"C:\Users\kokic\Desktop\Work\X\agents\music\track-01.mp3")
FFMPEG = r"C:\Users\kokic\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"

NAVY = (11, 31, 58)
TEAL = (20, 184, 166)
TEAL2 = (45, 212, 191)
WHITE = (255, 255, 255)
MUTED = (203, 213, 225)
CARD = (255, 255, 255)
CARD_TEXT = (15, 23, 42)
CARD_MUTED = (51, 65, 85)

FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_R = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SB = r"C:\Windows\Fonts\seguisb.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [text]


def draw_wrapped(draw, text, x, y, fnt, fill, max_width, line_h=None):
    lines = wrap(draw, text, fnt, max_width)
    lh = line_h or int(fnt.size * 1.25)
    for i, line in enumerate(lines):
        draw.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


def rounded_rect(draw, xy, radius, fill):
    draw.rounded_rectangle(xy, radius=radius, fill=fill)


def make_instagram(post):
    W, H = 1080, 1080
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    # top accent
    d.rectangle([0, 0, W, 10], fill=TEAL)
    # kicker pill
    kf = font(FONT_B, 28)
    kw = d.textlength(post["eyebrow"], font=kf)
    pad_x, pad_y = 28, 14
    kx, ky = 80, 68
    rounded_rect(d, [kx, ky, kx + kw + pad_x * 2, ky + 28 + pad_y * 2], 40, TEAL)
    d.text((kx + pad_x, ky + pad_y - 2), post["eyebrow"], font=kf, fill=NAVY)

    # headline
    hf = font(FONT_B, 74)
    y = draw_wrapped(d, post["headline"], 80, 160, hf, WHITE, 920, line_h=84)

    # sub
    sf = font(FONT_R, 34)
    y = draw_wrapped(d, post["sub"], 80, y + 14, sf, MUTED, 920, line_h=44)

    # cards
    cards = post["cards"]
    gap = 28
    card_w = (920 - gap * (len(cards) - 1)) // len(cards)
    # measure content height to size cards to content (avoid half-empty look)
    tf = font(FONT_B, 42)
    bf = font(FONT_R, 30)
    max_content = 0
    for c in cards:
        # title height
        tlines = wrap(d, c["title"], tf, card_w - 64)
        blines = wrap(d, c["body"], bf, card_w - 64)
        content_h = 32 + 54 + 20 + len(tlines) * 50 + 16 + len(blines) * 40 + 32
        max_content = max(max_content, content_h)
    card_h = max(260, min(max_content, 380))
    # place cards so footer fits
    card_top = y + 36
    # if too low, nudge up a bit (shouldn't happen with short content)
    if card_top + card_h > H - 130:
        card_top = H - 130 - card_h

    for i, c in enumerate(cards):
        cx = 80 + i * (card_w + gap)
        cy = card_top
        rounded_rect(d, [cx, cy, cx + card_w, cy + card_h], 28, CARD)
        # number circle
        nf = font(FONT_B, 30)
        d.ellipse([cx + 32, cy + 28, cx + 86, cy + 82], fill=TEAL)
        num = str(i + 1)
        nw = d.textlength(num, font=nf)
        d.text((cx + 59 - nw / 2, cy + 36), num, font=nf, fill=NAVY)
        # title
        ty = draw_wrapped(d, c["title"], cx + 32, cy + 102, tf, CARD_TEXT, card_w - 64, line_h=50)
        # body
        draw_wrapped(d, c["body"], cx + 32, ty + 12, bf, CARD_MUTED, card_w - 64, line_h=40)

    # footer
    ff = font(FONT_SB, 30)
    footer = post["footer"]
    fw = d.textlength(footer, font=ff)
    d.text(((W - fw) / 2, H - 78), footer, font=ff, fill=TEAL2)
    # brand
    bf2 = font(FONT_B, 26)
    brand = "kiteledger.de"
    bw = d.textlength(brand, font=bf2)
    d.text((W - bw - 80, H - 78), brand, font=bf2, fill=(120, 150, 180))
    return img


def make_linkedin(post):
    W, H = 1200, 627
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 8], fill=TEAL)
    # left content
    kf = font(FONT_B, 24)
    kw = d.textlength(post["eyebrow"], font=kf)
    kx, ky = 70, 52
    rounded_rect(d, [kx, ky, kx + kw + 44, ky + 48], 30, TEAL)
    d.text((kx + 22, ky + 8), post["eyebrow"], font=kf, fill=NAVY)

    hf = font(FONT_B, 60)
    y = draw_wrapped(d, post["headline"], 70, 135, hf, WHITE, 660, line_h=70)
    sf = font(FONT_R, 30)
    y = draw_wrapped(d, post["sub"], 70, y + 18, sf, MUTED, 660, line_h=40)

    # right card - size to content
    cx, cw = 790, 340
    tf = font(FONT_B, 32)
    bf = font(FONT_R, 26)
    # measure
    yy_measure = 0
    for c in post["cards"][:3]:
        yy_measure += 4
        tlines = wrap(d, c["title"], font(FONT_SB, 28), cw - 96)
        blines = wrap(d, c["body"], bf, cw - 96)
        yy_measure += len(tlines) * 36 + 6 + len(blines) * 34 + 22
    ch = min(500, 90 + yy_measure + 30)
    cy = 60
    rounded_rect(d, [cx, cy, cx + cw, cy + ch], 28, CARD)
    d.text((cx + 30, cy + 28), "So geht's", font=tf, fill=CARD_TEXT)
    yy = cy + 88
    for i, c in enumerate(post["cards"][:3], 1):
        # bullet
        d.ellipse([cx + 28, yy + 4, cx + 52, yy + 28], fill=TEAL)
        nf = font(FONT_B, 18)
        ns = str(i)
        nw = d.textlength(ns, font=nf)
        d.text((cx + 40 - nw / 2, yy + 5), ns, font=nf, fill=NAVY)
        yy = draw_wrapped(d, c["title"], cx + 66, yy, font(FONT_SB, 28), CARD_TEXT, cw - 96, line_h=36)
        yy = draw_wrapped(d, c["body"], cx + 66, yy + 6, bf, CARD_MUTED, cw - 96, line_h=34)
        yy += 18

    ff = font(FONT_SB, 28)
    d.text((70, H - 70), post["footer"], font=ff, fill=TEAL2)
    bf2 = font(FONT_B, 24)
    d.text((70, H - 110), "kiteledger.de", font=bf2, fill=(120, 150, 180))
    return img


def make_tiktok_bg(post):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 12], fill=TEAL)
    d.rectangle([0, H - 220, W, H], fill=(8, 24, 48))

    kf = font(FONT_B, 34)
    kw = d.textlength(post["eyebrow"], font=kf)
    kx, ky = 80, 180
    rounded_rect(d, [kx, ky, kx + kw + 56, ky + 64], 40, TEAL)
    d.text((kx + 28, ky + 12), post["eyebrow"], font=kf, fill=NAVY)

    hf = font(FONT_B, 90)
    y = draw_wrapped(d, post["headline"], 80, 320, hf, WHITE, 920, line_h=102)
    sf = font(FONT_R, 40)
    y = draw_wrapped(d, post["sub"], 80, y + 28, sf, MUTED, 920, line_h=52)

    # steps
    yy = y + 70
    for i, c in enumerate(post["cards"][:3], 1):
        rounded_rect(d, [80, yy, 1000, yy + 170], 28, (20, 45, 78))
        d.ellipse([112, yy + 45, 176, yy + 109], fill=TEAL)
        nf = font(FONT_B, 36)
        ns = str(i)
        nw = d.textlength(ns, font=nf)
        d.text((144 - nw / 2, yy + 52), ns, font=nf, fill=NAVY)
        draw_wrapped(d, c["title"], 200, yy + 32, font(FONT_B, 42), WHITE, 740, line_h=50)
        draw_wrapped(d, c["body"], 200, yy + 86, font(FONT_R, 30), MUTED, 740, line_h=38)
        yy += 200

    ff = font(FONT_B, 44)
    footer = post["footer"]
    fw = d.textlength(footer, font=ff)
    d.text(((W - fw) / 2, H - 160), footer, font=ff, fill=TEAL2)
    bf2 = font(FONT_R, 32)
    d.text((80, H - 100), "kiteledger.de – Link im Profil", font=bf2, fill=MUTED)
    return img


def make_tiktok_mp4(bg_path, out_path, music_path):
    # 10s still image + music, 1080x1920
    cmd = [
        FFMPEG, "-y",
        "-loop", "1", "-i", str(bg_path),
        "-i", str(music_path),
        "-t", "10",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        str(out_path)
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or "")[-400:]


POSTS = [
    {
        "folder": "2026-12-15_pdf-ist-keine-e-rechnung",
        "eyebrow": "E-RECHNUNG 2027",
        "headline": "PDF ist keine E-Rechnung.",
        "sub": "Für Freiberufler und kleine Unternehmen: So wirst du ohne Softwarewechsel fit.",
        "cards": [
            {"title": "PDF hochladen", "body": "Deine bestehende Rechnung aus Word oder Excel."},
            {"title": "Daten prüfen", "body": "KiteLedger erkennt die Felder. Du kontrollierst."},
            {"title": "ZUGFeRD laden", "body": "E-Rechnung mit Prüfbericht herunterladen."},
        ],
        "footer": "3 Konvertierungen/Monat kostenlos",
        "instagram_md": """# Instagram

Asset: instagram.png

PDF ist keine E-Rechnung.

Wenn du deine Rechnungen in Word oder Excel schreibst, brauchst du trotzdem eine Lösung für die E-Rechnung.

Mit KiteLedger:
1. PDF hochladen
2. Daten prüfen
3. ZUGFeRD-PDF mit Prüfbericht herunterladen

3 Konvertierungen pro Monat kostenlos
Ohne Registrierung
Für Freiberufler und Kleinunternehmen

Link in der Bio: kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #Freiberufler #Kleinunternehmen #Selbstständig #Buchhaltung #Rechnung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

PDF ist keine E-Rechnung.

Seit 1.1.2025 müssen Unternehmen E-Rechnungen empfangen können. Ab 1.1.2027 wird das Ausstellen für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B verpflichtend, ab 1.1.2028 für alle.

Wer in Word oder Excel rechnet, muss nicht sofort das Programm wechseln: PDF hochladen, Daten prüfen, ZUGFeRD-PDF mit technischem Prüfbericht herunterladen (XSD + Schematron).

3 Konvertierungen pro Kalendermonat kostenlos, ohne Registrierung.
https://kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #Freiberufler #Kleinunternehmen
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
PDF ist keine E-Rechnung! So machst du aus deiner Word/Excel-Rechnung eine ZUGFeRD-E-Rechnung in 3 Schritten. 3x pro Monat kostenlos. Link im Profil. #ERechnung #ZUGFeRD #Freelancer #Buchhaltung #Selbstständig #Kleinunternehmen
""",
    },
    {
        "folder": "2026-12-16_word-excel-zu-zugferd",
        "eyebrow": "OHNE SOFTWAREWECHSEL",
        "headline": "Word/Excel reicht als Start.",
        "sub": "Aus deiner bestehenden PDF-Rechnung wird eine ZUGFeRD-E-Rechnung.",
        "cards": [
            {"title": "PDF hochladen", "body": "Rechnung aus Word oder Excel als PDF exportieren."},
            {"title": "Daten prüfen", "body": "Erkannte Felder kontrollieren und ergänzen."},
            {"title": "ZUGFeRD laden", "body": "Download mit technischem Prüfbericht."},
        ],
        "footer": "3 Konvertierungen/Monat kostenlos",
        "instagram_md": """# Instagram

Asset: instagram.png

Du schreibst Rechnungen in Word oder Excel?

Dann brauchst du keinen großen Softwarewechsel.

So geht's:
1. PDF hochladen
2. Daten prüfen
3. ZUGFeRD-PDF laden

Mit technischem Prüfbericht. 3x/Monat kostenlos. Ohne Registrierung.

Link in der Bio: kiteledger.de

#ERechnung #ZUGFeRD #Word #Excel #Freiberufler #Handwerk #Selbstständig #Rechnung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Du schreibst Rechnungen in Word oder Excel? Dafür brauchst du keine neue Buchhaltungssoftware.

So funktioniert's mit KiteLedger:
1. PDF-Rechnung hochladen
2. Erkannte Daten prüfen und ergänzen
3. ZUGFeRD-PDF herunterladen – mit technischem Prüfbericht (XSD + Schematron, Summenabgleich)

3 Konvertierungen pro Kalendermonat kostenlos. Ohne Registrierung. DATEV-CSV-Export (SKR03/04) auch im kostenlosen Plan.

https://kiteledger.de

#ERechnung #ZUGFeRD #Freiberufler #Handwerk #Kleinunternehmen
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Rechnungen in Word/Excel? Kein neues Programm nötig. PDF hochladen, prüfen, ZUGFeRD-E-Rechnung runterladen. 3x gratis/Monat. Link im Profil. #ERechnung #Excel #Word #Freelancer #Buchhaltung #Selbstständig
""",
    },
    {
        "folder": "2026-12-17_xrechnung-vs-zugferd",
        "eyebrow": "FORMAT-WISSEN",
        "headline": "XRechnung oder ZUGFeRD?",
        "sub": "Beides kann gültig sein. Der Unterschied ist einfach.",
        "cards": [
            {"title": "XRechnung", "body": "Reine XML-Datei. Gut für Maschinen und Behörden."},
            {"title": "ZUGFeRD", "body": "PDF plus eingebettetes XML. Für Mensch und System."},
            {"title": "Wichtig", "body": "Gültig ab Profil EN 16931 (COMFORT)."},
        ],
        "footer": "ZUGFeRD aus PDF erstellen: kiteledger.de",
        "instagram_md": """# Instagram

Asset: instagram.png

XRechnung vs. ZUGFeRD – kurz erklärt:

XRechnung = nur XML (Maschine liest)
ZUGFeRD = PDF + eingebettetes XML (Mensch + Maschine)

Wichtig: Nur ZUGFeRD ab Profil EN 16931 (COMFORT) ist als E-Rechnung gültig. MINIMUM/BASIC-WL reichen nicht.

KiteLedger macht aus deiner PDF eine ZUGFeRD-E-Rechnung mit Prüfbericht.

Link in der Bio: kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #Freiberufler #Buchhaltung #Selbstständig
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

XRechnung oder ZUGFeRD – was ist der Unterschied?

XRechnung ist eine reine XML-Datei. Maschinen können sie lesen, Menschen ohne Viewer nicht.

ZUGFeRD ist ein PDF mit eingebetteter XML-Datei. Das PDF sieht aus wie immer – maßgeblich sind die eingebetteten XML-Daten.

Wichtig: Für die E-Rechnungspflicht reicht ZUGFeRD nur ab Profil EN 16931 (COMFORT). MINIMUM und BASIC-WL reichen nicht.

KiteLedger erzeugt ZUGFeRD (EN 16931) aus deiner PDF-Rechnung und prüft XML gegen XSD und Schematron.

https://kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #EN16931
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
XRechnung vs. ZUGFeRD – der einfache Unterschied. Und warum MINIMUM nicht reicht. Link im Profil. #ERechnung #ZUGFeRD #XRechnung #Buchhaltung #Freelancer
""",
    },
    {
        "folder": "2026-12-18_pruefbericht-xsd-schematron",
        "eyebrow": "PRÜFBERICHT",
        "headline": "Vor dem Versand prüfen.",
        "sub": "Ein PDF kann gut aussehen – und die XML trotzdem fehlerhaft sein.",
        "cards": [
            {"title": "XSD", "body": "Prüft die Struktur der XML-Datei."},
            {"title": "Schematron", "body": "Prüft Geschäftsregeln und Pflichtfelder."},
            {"title": "Summen", "body": "Prüft Netto, Steuer und Brutto."},
        ],
        "footer": "Prüfbericht inklusive bei KiteLedger",
        "instagram_md": """# Instagram

Asset: instagram.png

Warum ein Prüfbericht wichtig ist:

Eine ZUGFeRD-Rechnung sieht aus wie ein normales PDF. Entscheidend ist aber die eingebettete XML.

KiteLedger prüft vor dem Download:
- XSD (Struktur)
- Schematron (Regeln)
- Summenabgleich

Ergebnis: Prüfbericht zum Download.

Link in der Bio: kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #Freiberufler #Buchhaltung #Selbstständig
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Eine ZUGFeRD-Rechnung sieht aus wie ein normales PDF. Maßgeblich sind aber die eingebetteten XML-Daten.

Deshalb prüft KiteLedger vor dem Download:
- XML gegen XSD (Struktur)
- XML gegen Schematron (Geschäftsregeln)
- Summenabgleich (Netto, Steuer, Brutto)

Das Ergebnis gibt es als Prüfbericht. Eine unabhängige PDF/A-3-Konformitätsprüfung gibt es nicht.

https://kiteledger.de

#ERechnung #ZUGFeRD #EN16931 #Buchhaltung
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
E-Rechnung verschickt, aber falsch aufgebaut? Darum zählt der Prüfbericht: XSD, Schematron, Summencheck. Link im Profil. #ERechnung #ZUGFeRD #Buchhaltung #Freelancer #Selbstständig
""",
    },
    {
        "folder": "2026-12-19_kleinunternehmer-empfangen-ausstellen",
        "eyebrow": "KLEINUNTERNEHMER",
        "headline": "§ 19 UStG: Was gilt für dich?",
        "sub": "Kleinunternehmer müssen empfangen – ausstellen ist anders geregelt.",
        "cards": [
            {"title": "Empfangen", "body": "Seit 1.1.2025 Pflicht. E-Mail-Postfach reicht."},
            {"title": "Ausstellen", "body": "Nach § 19 UStG von der Pflicht ausgenommen."},
            {"title": "Aufbewahren", "body": "8 Jahre im Originalformat (§ 147 AO, § 14b UStG)."},
        ],
        "footer": "Freiwillig umstellen: kiteledger.de",
        "instagram_md": """# Instagram

Asset: instagram.png

Kleinunternehmer (§ 19 UStG) und E-Rechnung:

Empfangen? Pflicht seit 1.1.2025.
Ausstellen? Von der E-Rechnungspflicht ausgenommen.
Aufbewahren? 8 Jahre im Originalformat (§ 147 AO, § 14b UStG).

Du willst trotzdem ZUGFeRD senden? KiteLedger macht's aus deiner PDF. 3x/Monat kostenlos.

Link in der Bio: kiteledger.de

#Kleinunternehmer #ERechnung #ZUGFeRD #Freiberufler #Selbstständig #Steuern #Buchhaltung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Kleinunternehmer nach § 19 UStG: Was gilt bei der E-Rechnung?

Empfangen: seit 1.1.2025 Pflicht – ein E-Mail-Postfach reicht.
Ausstellen: von der E-Rechnungspflicht ausgenommen.
Aufbewahren: 8 Jahre im Originalformat (§ 147 AO, § 14b UStG).

Wenn du freiwillig auf ZUGFeRD umstellen willst oder Kunden es anfordern: KiteLedger wandelt deine PDF-Rechnung in eine ZUGFeRD-E-Rechnung (EN 16931) um – 3 Konvertierungen pro Monat kostenlos.

https://kiteledger.de

#ERechnung #Kleinunternehmer #Freiberufler #ZUGFeRD #Steuern
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Kleinunternehmer: musst du E-Rechnungen schicken? Kurz: empfangen ja, ausstellen ausgenommen. Link im Profil. #Kleinunternehmer #ERechnung #Steuern #Freelancer #Selbstständig
""",
    },
    {
        "folder": "2026-12-20_datev-export-auch-gratis",
        "eyebrow": "AUCH IM GRATIS-PLAN",
        "headline": "DATEV-Export inklusive.",
        "sub": "ZUGFeRD umwandeln und Buchungsdaten als DATEV-CSV mitnehmen.",
        "cards": [
            {"title": "Hochladen", "body": "PDF-Rechnung in KiteLedger laden."},
            {"title": "Prüfen", "body": "Daten kontrollieren und ZUGFeRD erstellen."},
            {"title": "DATEV-CSV", "body": "Export als SKR03/SKR04 auch kostenlos."},
        ],
        "footer": "3 Konvertierungen/Monat kostenlos",
        "instagram_md": """# Instagram

Asset: instagram.png

DATEV-Export auch im kostenlosen Plan.

Mit KiteLedger kannst du deine PDF-Rechnung in ZUGFeRD umwandeln und die Buchungsdaten als DATEV-CSV (SKR03/SKR04) exportieren.

3 Konvertierungen pro Kalendermonat kostenlos. Ohne Registrierung.

Link in der Bio: kiteledger.de

#ERechnung #DATEV #ZUGFeRD #Buchhaltung #Freiberufler #Kleinunternehmen #Selbstständig
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

DATEV-Export ist auch im kostenlosen Plan von KiteLedger enthalten.

Ablauf:
1. PDF-Rechnung hochladen
2. Daten prüfen
3. ZUGFeRD-PDF herunterladen + DATEV-CSV (SKR03/SKR04) exportieren

3 Konvertierungen pro Kalendermonat kostenlos, ohne Registrierung.

https://kiteledger.de

#ERechnung #DATEV #ZUGFeRD #Buchhaltung #Freiberufler
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
DATEV-Export auch gratis. PDF hochladen, ZUGFeRD bekommen, DATEV-CSV (SKR03/SKR04) mitnehmen. Link im Profil. #ERechnung #DATEV #Buchhaltung #Freelancer #ZUGFeRD
""",
    },
    {
        "folder": "2026-12-21_empfangspflicht-seit-2025",
        "eyebrow": "SCHON SEIT 2025",
        "headline": "Empfangen können ist Pflicht.",
        "sub": "Auch Kleinunternehmer müssen E-Rechnungen seit 1.1.2025 empfangen können.",
        "cards": [
            {"title": "E-Mail reicht", "body": "Ein E-Mail-Postfach genügt für den Empfang."},
            {"title": "Originalformat", "body": "8 Jahre aufbewahren (§ 147 AO, § 14b UStG)."},
            {"title": "Ausstellen", "body": "Wenn du musst: PDF in ZUGFeRD umwandeln."},
        ],
        "footer": "3 Konvertierungen/Monat kostenlos",
        "instagram_md": """# Instagram

Asset: instagram.png

Empfangen können ist schon Pflicht. Seit 1.1.2025.

Auch wenn du noch keine E-Rechnungen schreibst: empfangen können musst du sie.

Ein E-Mail-Postfach reicht.
8 Jahre im Originalformat aufbewahren (§ 147 AO, § 14b UStG).
Kleinunternehmer: Empfang ja, Ausstellung anders geregelt.

Wenn du ausstellen musst: kiteledger.de wandelt deine PDF in ZUGFeRD um (3x/Monat gratis).

Link in der Bio: kiteledger.de

#ERechnung #Kleinunternehmer #Freiberufler #Selbstständig #ZUGFeRD #Buchhaltung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

E-Rechnungen empfangen können: Das gilt schon seit dem 1. Januar 2025 – für alle Unternehmen, auch Kleinunternehmer.

Ein E-Mail-Postfach reicht. Wichtig: Die Datei muss 8 Jahre im Originalformat aufbewahrt werden (§ 147 AO, § 14b UStG). Ein Ausdruck reicht nicht.

Wenn du selbst E-Rechnungen ausstellen musst, kann KiteLedger aus deiner PDF-Rechnung eine ZUGFeRD-E-Rechnung (EN 16931) machen – mit Prüfbericht.

https://kiteledger.de

#ERechnung #ZUGFeRD #Kleinunternehmer #Freiberufler #Buchhaltung
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Schon gewusst? Seit 2025 muss jede Firma E-Rechnungen empfangen können. Auch Kleinunternehmer. Link im Profil. #ERechnung #Kleinunternehmer #Freelancer #Selbstständig #Buchhaltung #ZUGFeRD
""",
    },
    {
        "folder": "2026-12-22_frist-2027-2028",
        "eyebrow": "FRISTEN-CHECK",
        "headline": "Wann musst du wirklich?",
        "sub": "Die E-Rechnung kommt stufenweise. Der Empfang gilt schon jetzt.",
        "cards": [
            {"title": "2025", "body": "Empfangen können: alle Unternehmen."},
            {"title": "2027", "body": "Ausstellungspflicht: > 800.000 € Vorjahresumsatz (B2B)."},
            {"title": "2028", "body": "Ausstellungspflicht: alle Unternehmen im B2B."},
        ],
        "footer": "Jetzt vorbereiten: kiteledger.de",
        "instagram_md": """# Instagram

Asset: instagram.png

E-Rechnung: Wann musst du wirklich?

2025: Empfangen können (alle).
2027: Ausstellungspflicht bei > 800.000 € Vorjahresumsatz (inländisches B2B).
2028: Ausstellungspflicht für alle (inländisches B2B).

Ausnahmen beim Ausstellen: § 19 UStG, Kleinbeträge bis 250 €, Fahrausweise, B2C.

Vorbereiten ohne Softwarewechsel: kiteledger.de

Link in der Bio.

#ERechnung #ZUGFeRD #Freiberufler #Kleinunternehmen #Selbstständig #Buchhaltung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

E-Rechnung: Die Fristen im Überblick.

Seit 1. Januar 2025: Empfangspflicht für alle Unternehmen.
Ab 1. Januar 2027: Ausstellungspflicht für Unternehmen mit mehr als 800.000 € Vorjahresumsatz im inländischen B2B.
Ab 1. Januar 2028: Ausstellungspflicht für alle Unternehmen im inländischen B2B.

Ausnahmen beim Ausstellen: Kleinunternehmer nach § 19 UStG, Kleinbetragsrechnungen bis 250 €, Fahrausweise, B2C.

Wer in Word oder Excel schreibt, kann mit KiteLedger bestehende PDF-Rechnungen in ZUGFeRD (EN 16931) umwandeln – 3 Konvertierungen pro Kalendermonat kostenlos.

https://kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #Freiberufler
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
E-Rechnung Fristen: 2025 empfangen. 2027 über 800.000 € Vorjahresumsatz. 2028 alle. Link im Profil. #ERechnung #Freelancer #Selbstständig #Buchhaltung #ZUGFeRD
""",
    },
    {
        "folder": "2026-12-23_empfangspflicht-seit-2025",
        "eyebrow": "SCHON SEIT 2025",
        "headline": "Empfangspflicht gilt schon.",
        "sub": "Jede Firma muss E-Rechnungen empfangen können – auch ohne Ausstellpflicht.",
        "cards": [
            {"title": "Wer?", "body": "Alle Unternehmen, auch Kleinunternehmer."},
            {"title": "Wie?", "body": "Ein E-Mail-Postfach reicht aus."},
            {"title": "Ablage", "body": "8 Jahre im Originalformat aufbewahren."},
        ],
        "footer": "Mehr auf kiteledger.de",
        "instagram_md": """# Instagram

Asset: instagram.png

Die Empfangspflicht gilt schon seit 1.1.2025.

Das heißt: Du musst E-Rechnungen empfangen und verarbeiten können.

Gut zu wissen:
- Ein E-Mail-Postfach reicht.
- E-Rechnung 8 Jahre im Originalformat aufbewahren (§ 147 AO, § 14b UStG).
- Kleinunternehmer müssen auch empfangen.

Wenn du selbst ausstellen musst: KiteLedger wandelt deine PDF in ZUGFeRD um.

Link in der Bio: kiteledger.de

#ERechnung #Empfangspflicht #Freiberufler #Kleinunternehmer #Selbstständig #Buchhaltung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Seit 1. Januar 2025 gilt die Empfangspflicht für E-Rechnungen – für alle Unternehmen.

Das bedeutet nicht, dass du sofort E-Rechnungen verschicken musst. Aber du musst sie empfangen und elektronisch verarbeiten können. Ein E-Mail-Postfach reicht dafür.

Wichtig für die Ablage: E-Rechnungen 8 Jahre im Originalformat aufbewahren (§ 147 AO, § 14b UStG).

Wenn du ausstellen musst, hilft KiteLedger: PDF hochladen, Daten prüfen, ZUGFeRD (EN 16931) herunterladen.

https://kiteledger.de

#ERechnung #ZUGFeRD #Kleinunternehmen #Freiberufler #Buchhaltung
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
E-Rechnungen empfangen können: Pflicht seit 2025. Auch für Kleinunternehmer. Link im Profil. #ERechnung #Kleinunternehmer #Freelancer #Buchhaltung #Selbstständig
""",
    },
    {
        "folder": "2026-12-24_word-excel-ohne-softwarewechsel",
        "eyebrow": "KEIN SOFTWAREWECHSEL",
        "headline": "Von Word/Excel zu ZUGFeRD.",
        "sub": "Du kannst bei deinem Rechnungs-Layout bleiben und trotzdem E-Rechnungen liefern.",
        "cards": [
            {"title": "1. Export", "body": "Rechnung wie gewohnt als PDF speichern."},
            {"title": "2. Upload", "body": "PDF bei KiteLedger hochladen und prüfen."},
            {"title": "3. Download", "body": "ZUGFeRD-PDF mit Prüfbericht erhalten."},
        ],
        "footer": "Ohne Registrierung testen",
        "instagram_md": """# Instagram

Asset: instagram.png

Word oder Excel für Rechnungen? Kein Problem.

Du musst nicht auf eine große Buchhaltungssoftware umsteigen.

Mit KiteLedger:
1. PDF exportieren
2. Bei KiteLedger hochladen
3. ZUGFeRD-E-Rechnung herunterladen

3x pro Monat kostenlos. Ohne Registrierung.

Link in der Bio: kiteledger.de

#ERechnung #Word #Excel #ZUGFeRD #Freiberufler #Selbstständig #Buchhaltung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Viele Freiberufler schreiben Rechnungen weiter in Word oder Excel. Für die E-Rechnungspflicht braucht es dafür keinen kompletten Softwarewechsel.

Mit KiteLedger wird aus deiner PDF-Rechnung eine ZUGFeRD-E-Rechnung (EN 16931) inklusive technischem Prüfbericht (XSD + Schematron, Summenabgleich).

3 Konvertierungen pro Kalendermonat kostenlos. Ohne Registrierung.

https://kiteledger.de

#ERechnung #ZUGFeRD #Freiberufler #Handwerk #Kleinunternehmen
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Weiter in Word/Excel rechnen und trotzdem ZUGFeRD liefern. 3 Schritte, kein Softwarewechsel. Link im Profil. #ERechnung #Word #Excel #ZUGFeRD #Freelancer #Buchhaltung
""",
    },
    {
        "folder": "2026-12-25_xrechnung-vs-zugferd",
        "eyebrow": "KURZ ERKLÄRT",
        "headline": "ZUGFeRD oder XRechnung?",
        "sub": "Welches Format passt wann – und was für die Pflicht zählt.",
        "cards": [
            {"title": "ZUGFeRD", "body": "PDF + XML. Lesbar für dich und dein Kunde."},
            {"title": "XRechnung", "body": "Nur XML. Häufig bei Behörden genutzt."},
            {"title": "Pflicht", "body": "ZUGFeRD nur ab EN 16931 (COMFORT) gültig."},
        ],
        "footer": "PDF zu ZUGFeRD: kiteledger.de",
        "instagram_md": """# Instagram

Asset: instagram.png

ZUGFeRD oder XRechnung – was passt?

ZUGFeRD: PDF plus eingebettetes XML. Du siehst eine normale Rechnung.
XRechnung: nur XML. Eher für Behörden/B2G.

Für die E-Rechnungspflicht gilt: ZUGFeRD erst ab Profil EN 16931 (COMFORT).

KiteLedger erstellt ZUGFeRD (EN 16931) aus deiner PDF – mit Prüfbericht.

Link in der Bio: kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #Freiberufler #Selbstständig #Buchhaltung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

ZUGFeRD oder XRechnung?

ZUGFeRD ist ein hybrides Format: ein normales PDF mit eingebetteter XML-Datei. Praktisch im B2B-Alltag.
XRechnung ist eine reine XML-Datei und wird häufig bei Rechnungen an Behörden verwendet.

Für die E-Rechnungspflicht ist bei ZUGFeRD wichtig: nur Profile ab EN 16931 (COMFORT) gelten als E-Rechnung. MINIMUM und BASIC-WL reichen nicht.

https://kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #EN16931 #Buchhaltung
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
ZUGFeRD oder XRechnung? Kurz erklärt – und welches Profil wirklich zählt. Link im Profil. #ERechnung #ZUGFeRD #XRechnung #Freelancer #Buchhaltung
""",
    },
    {
        "folder": "2026-12-26_kleinunternehmer-e-rechnung",
        "eyebrow": "KLEINUNTERNEHMER",
        "headline": "Kleinunternehmer: Was tun?",
        "sub": "Empfangen ist Pflicht. Ausstellen ist nach § 19 UStG ausgenommen.",
        "cards": [
            {"title": "Empfangen", "body": "Seit 1.1.2025 Pflicht. E-Mail reicht."},
            {"title": "Ausstellen", "body": "Ausgenommen nach § 19 UStG."},
            {"title": "Optional", "body": "Freiwillig ZUGFeRD aus PDF erstellen."},
        ],
        "footer": "3x/Monat kostenlos: kiteledger.de",
        "instagram_md": """# Instagram

Asset: instagram.png

Kleinunternehmer und E-Rechnung – kurz und klar:

Du musst E-Rechnungen empfangen können (seit 1.1.2025).
Du bist vom Ausstellen nach § 19 UStG ausgenommen.
E-Rechnungen 8 Jahre im Originalformat aufbewahren (§ 147 AO, § 14b UStG).

Wenn ein Kunde ZUGFeRD will: KiteLedger macht aus deiner PDF eine E-Rechnung.

Link in der Bio: kiteledger.de

#Kleinunternehmer #ERechnung #ZUGFeRD #Freiberufler #Selbstständig #Buchhaltung
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Kleinunternehmer nach § 19 UStG und die E-Rechnung – was gilt?

Empfangen: ja, seit 1.1.2025. Ein E-Mail-Postfach reicht.
Ausstellen: von der E-Rechnungspflicht ausgenommen.
Aufbewahrung: 8 Jahre im Originalformat (§ 147 AO, § 14b UStG).

Wenn du trotzdem eine ZUGFeRD-E-Rechnung brauchst, kannst du deine PDF-Rechnung mit KiteLedger umwandeln (EN 16931, Prüfbericht). 3 Konvertierungen pro Monat kostenlos.

https://kiteledger.de

#ERechnung #Kleinunternehmer #ZUGFeRD #Freiberufler #Steuern
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Kleinunternehmer: E-Rechnung empfangen ja, ausstellen ausgenommen. Kurz erklärt. Link im Profil. #Kleinunternehmer #ERechnung #Freelancer #Selbstständig #Steuern
""",
    },
]


def main():
    # self-check for ? replacement patterns in our source data
    import re
    for p in POSTS:
        blob = json.dumps(p, ensure_ascii=False)
        bad = re.findall(r'[A-Za-zÄÖÜäöüß]\?[A-Za-zÄÖÜäöüß]', blob)
        if bad:
            print('BAD SOURCE', p['folder'], bad[:5])
            return 2

    for p in POSTS:
        d = BASE / p["folder"]
        d.mkdir(parents=True, exist_ok=True)
        # write md files
        (d / "instagram.md").write_text(p["instagram_md"], encoding="utf-8")
        (d / "linkedin.md").write_text(p["linkedin_md"], encoding="utf-8")
        (d / "tiktok.md").write_text(p["tiktok_md"], encoding="utf-8")

        # images
        ig = make_instagram(p)
        ig.save(d / "instagram.png", "PNG", optimize=True)
        li = make_linkedin(p)
        li.save(d / "linkedin.png", "PNG", optimize=True)
        bg = make_tiktok_bg(p)
        bg.save(d / "tiktok-bg.png", "PNG", optimize=True)

        ok, err = make_tiktok_mp4(d / "tiktok-bg.png", d / "tiktok.mp4", MUSIC)
        print(("OK" if ok else "ERR"), p["folder"], "mp4")
        if not ok:
            print(err)

        meta = {
            "date": p["folder"][:10],
            "topic": p["headline"],
            "facts_used": [
                "ZUGFeRD ab EN 16931 (COMFORT) für Pflicht gültig",
                "3 Konvertierungen pro Kalendermonat kostenlos, ohne Registrierung",
                "Prüfbericht (XSD + Schematron, Summenabgleich)",
                "Empfangspflicht seit 1.1.2025; Ausstellen B2B >800k 2027, alle 2028",
                "Kleinunternehmer § 19 UStG: Empfang ja, Ausstellung ausgenommen",
                "Aufbewahrung 8 Jahre im Originalformat (§ 147 AO, § 14b UStG)",
                "DATEV-CSV SKR03/SKR04 auch im kostenlosen Plan"
            ],
            "status": "ready"
        }
        (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("done", p["folder"])

if __name__ == "__main__":
    raise SystemExit(main())
