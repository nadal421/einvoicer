import json, subprocess, pathlib, re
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
TIP_BG = (20, 45, 78)

FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_R = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SB = r"C:\Windows\Fonts\seguisb.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    words = text.replace("\n", " ").split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            # if a single word is too long, hard-break it
            if draw.textlength(w, font=fnt) > max_width:
                chunk = ""
                for ch in w:
                    if draw.textlength(chunk + ch, font=fnt) <= max_width:
                        chunk += ch
                    else:
                        if chunk:
                            lines.append(chunk)
                        chunk = ch
                cur = chunk
            else:
                cur = w
    if cur:
        lines.append(cur)
    return lines or [text]


def draw_wrapped(draw, text, x, y, fnt, fill, max_width, line_h=None):
    lines = wrap(draw, text, fnt, max_width)
    lh = line_h or int(getattr(fnt, "size", 28) * 1.25)
    for i, line in enumerate(lines):
        draw.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh, len(lines)


def rounded_rect(draw, xy, radius, fill):
    draw.rounded_rectangle(xy, radius=radius, fill=fill)


def fit_text(draw, text, font_path, max_size, min_size, max_width, max_lines=3):
    for size in range(max_size, min_size - 1, -2):
        f = font(font_path, size)
        lines = wrap(draw, text, f, max_width)
        if len(lines) <= max_lines:
            return f, lines
    f = font(font_path, min_size)
    return f, wrap(draw, text, f, max_width)[:max_lines]


def draw_fit(draw, text, x, y, font_path, max_size, min_size, fill, max_width, max_lines=3, line_h_ratio=1.25):
    f, lines = fit_text(draw, text, font_path, max_size, min_size, max_width, max_lines)
    lh = int(getattr(f, "size", min_size) * line_h_ratio)
    for i, line in enumerate(lines):
        draw.text((x, y + i * lh), line, font=f, fill=fill)
    return y + len(lines) * lh


def make_instagram(post):
    W, H = 1080, 1080
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=TEAL)
    kf = font(FONT_B, 28)
    kw = d.textlength(post["eyebrow"], font=kf)
    kx, ky = 80, 64
    rounded_rect(d, [kx, ky, kx + kw + 56, ky + 56], 40, TEAL)
    d.text((kx + 28, ky + 12), post["eyebrow"], font=kf, fill=NAVY)

    hf = font(FONT_B, 72)
    y, _ = draw_wrapped(d, post["headline"], 80, 150, hf, WHITE, 920, line_h=82)
    sf = font(FONT_R, 32)
    y, _ = draw_wrapped(d, post["sub"], 80, y + 12, sf, MUTED, 920, line_h=42)

    cards = post["cards"]
    gap = 24
    card_w = (920 - gap * (len(cards) - 1)) // len(cards)
    tip_h = 74
    footer_area = 120
    card_top = y + 28
    card_h = H - card_top - footer_area - tip_h - 20
    if card_h < 300:
        card_h = 300
    # draw cards
    for i, c in enumerate(cards):
        cx = 80 + i * (card_w + gap)
        cy = card_top
        rounded_rect(d, [cx, cy, cx + card_w, cy + card_h], 28, CARD)
        nf = font(FONT_B, 28)
        d.ellipse([cx + 28, cy + 26, cx + 80, cy + 78], fill=TEAL)
        num = str(i + 1)
        nw = d.textlength(num, font=nf)
        d.text((cx + 54 - nw / 2, cy + 34), num, font=nf, fill=NAVY)
        title_bottom = draw_fit(d, c["title"], cx + 28, cy + 98, FONT_B, 40, 30, CARD_TEXT, card_w - 56, max_lines=3, line_h_ratio=1.2)
        draw_fit(d, c["body"], cx + 28, title_bottom + 14, FONT_R, 28, 22, CARD_MUTED, card_w - 56, max_lines=4, line_h_ratio=1.3)

    # tip / footer band
    tip_y = card_top + card_h + 18
    rounded_rect(d, [80, tip_y, 1000, tip_y + tip_h], 20, TIP_BG)
    tip_font = font(FONT_SB, 28)
    tip = post["footer"]
    # fit tip in one line
    while d.textlength(tip, font=tip_font) > 860 and tip_font.size > 22:
        tip_font = font(FONT_SB, tip_font.size - 2)
    tw = d.textlength(tip, font=tip_font)
    d.text((540 - tw / 2, tip_y + 20), tip, font=tip_font, fill=TEAL2)
    brand = font(FONT_B, 24)
    d.text((430, H - 52), "kiteledger.de", font=brand, fill=(140, 165, 190))
    return img


def make_linkedin(post):
    W, H = 1200, 627
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 8], fill=TEAL)
    kf = font(FONT_B, 24)
    kw = d.textlength(post["eyebrow"], font=kf)
    kx, ky = 70, 48
    rounded_rect(d, [kx, ky, kx + kw + 44, ky + 48], 30, TEAL)
    d.text((kx + 22, ky + 8), post["eyebrow"], font=kf, fill=NAVY)

    hf = font(FONT_B, 58)
    y, _ = draw_wrapped(d, post["headline"], 70, 126, hf, WHITE, 650, line_h=68)
    sf = font(FONT_R, 28)
    y, _ = draw_wrapped(d, post["sub"], 70, y + 14, sf, MUTED, 650, line_h=38)

    # tip on left bottom
    tip = post["footer"]
    rounded_rect(d, [70, 500, 730, 572], 18, TIP_BG)
    tfont = font(FONT_SB, 26)
    while d.textlength(tip, font=tfont) > 620 and tfont.size > 20:
        tfont = font(FONT_SB, tfont.size - 2)
    d.text((92, 522), tip, font=tfont, fill=TEAL2)

    # right card
    cx, cw = 790, 340
    cy, ch = 48, 530
    rounded_rect(d, [cx, cy, cx + cw, cy + ch], 28, CARD)
    d.text((cx + 30, cy + 26), "So geht's", font=font(FONT_B, 32), fill=CARD_TEXT)
    yy = cy + 86
    slot = (ch - 110) // 3
    for i, c in enumerate(post["cards"][:3], 1):
        d.ellipse([cx + 28, yy + 2, cx + 52, yy + 26], fill=TEAL)
        ns = str(i)
        nf = font(FONT_B, 18)
        nw = d.textlength(ns, font=nf)
        d.text((cx + 40 - nw / 2, yy + 3), ns, font=nf, fill=NAVY)
        title_bottom = draw_fit(d, c["title"], cx + 66, yy - 2, FONT_SB, 28, 22, CARD_TEXT, cw - 96, max_lines=2, line_h_ratio=1.2)
        body_bottom = draw_fit(d, c["body"], cx + 66, title_bottom + 6, FONT_R, 24, 20, CARD_MUTED, cw - 96, max_lines=3, line_h_ratio=1.25)
        yy = max(yy + slot, body_bottom + 16)

    d.text((70, 590), "kiteledger.de", font=font(FONT_B, 24), fill=(120, 150, 180))
    return img


def make_tiktok_bg(post):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 12], fill=TEAL)
    d.rectangle([0, H - 220, W, H], fill=(8, 24, 48))

    kf = font(FONT_B, 34)
    kw = d.textlength(post["eyebrow"], font=kf)
    kx, ky = 80, 170
    rounded_rect(d, [kx, ky, kx + kw + 56, ky + 64], 40, TEAL)
    d.text((kx + 28, ky + 12), post["eyebrow"], font=kf, fill=NAVY)

    hf = font(FONT_B, 88)
    y, _ = draw_wrapped(d, post["headline"], 80, 300, hf, WHITE, 920, line_h=100)
    sf = font(FONT_R, 40)
    y, _ = draw_wrapped(d, post["sub"], 80, y + 24, sf, MUTED, 920, line_h=52)

    yy = y + 60
    for i, c in enumerate(post["cards"][:3], 1):
        rounded_rect(d, [80, yy, 1000, yy + 190], 28, (20, 45, 78))
        d.ellipse([112, yy + 52, 176, yy + 116], fill=TEAL)
        nf = font(FONT_B, 36)
        ns = str(i)
        nw = d.textlength(ns, font=nf)
        d.text((144 - nw / 2, yy + 60), ns, font=nf, fill=NAVY)
        tb = draw_fit(d, c["title"], 200, yy + 30, FONT_B, 42, 32, WHITE, 740, max_lines=2, line_h_ratio=1.2)
        draw_fit(d, c["body"], 200, tb + 10, FONT_R, 30, 24, MUTED, 740, max_lines=2, line_h_ratio=1.25)
        yy += 220

    ff = font(FONT_B, 42)
    footer = post["footer"]
    fw = d.textlength(footer, font=ff)
    d.text(((W - fw) / 2, H - 160), footer, font=ff, fill=TEAL2)
    d.text((80, H - 100), "kiteledger.de – Link im Profil", font=font(FONT_R, 32), fill=MUTED)
    return img


def make_tiktok_mp4(bg_path, out_path, music_path):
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
        "folder": "2026-12-19_kleinunternehmer-empfangen-ausstellen",
        "eyebrow": "KLEINUNTERNEHMER",
        "headline": "§ 19 UStG: Was gilt für dich?",
        "sub": "Kleinunternehmer müssen empfangen – ausstellen ist anders geregelt.",
        "cards": [
            {"title": "Empfangen", "body": "Seit 1.1.2025 Pflicht. E-Mail-Postfach reicht."},
            {"title": "Ausstellen", "body": "Nach § 19 UStG von der Pflicht ausgenommen."},
            {"title": "Aufbewahrung", "body": "8 Jahre im Originalformat (§ 147 AO, § 14b UStG)."},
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
        "folder": "2026-12-23_leitweg-id-b2g",
        "eyebrow": "B2G / XRECHNUNG",
        "headline": "Wann brauchst du eine Leitweg-ID?",
        "sub": "Wenn du an Behörden in Deutschland rechnest, ist die Leitweg-ID oft Pflicht.",
        "cards": [
            {"title": "Was ist das?", "body": "Eine Kennung, die deine Rechnung der Behörde zuordnet."},
            {"title": "Wann nötig?", "body": "Bei XRechnungen an öffentliche Auftraggeber (B2G)."},
            {"title": "Woher?", "body": "Vom Auftraggeber erfragen oder im Vergabeportal finden."},
        ],
        "footer": "Tipp: Leitweg-ID vor dem Versand prüfen",
        "instagram_md": """# Instagram

Asset: instagram.png

Leitweg-ID: Wann brauchst du sie?

Wenn du an eine Behörde in Deutschland rechnest (B2G), brauchst du oft eine Leitweg-ID.

Was ist das?
Eine Kennung, die deine Rechnung dem richtigen öffentlichen Auftraggeber zuordnet.

Wann nötig?
Bei XRechnungen an öffentliche Auftraggeber.

Woher bekommst du sie?
Direkt vom Auftraggeber oder über das jeweilige Vergabeportal.

Link in der Bio: kiteledger.de

#ERechnung #XRechnung #LeitwegID #B2G #Freiberufler #Buchhaltung #Selbstständig
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Leitweg-ID: Wann brauchst du sie?

Wenn du an Behörden in Deutschland rechnest (B2G), ist die Leitweg-ID oft ein Pflichtfeld in der XRechnung. Sie sorgt dafür, dass die Rechnung beim richtigen öffentlichen Auftraggeber ankommt.

Kurz gesagt:
- Was: Kennung zur Zuordnung der Rechnung
- Wann: bei XRechnungen an öffentliche Auftraggeber
- Woher: vom Auftraggeber oder aus dem Vergabeportal

Tipp: Leitweg-ID vor dem Versand prüfen, damit die Rechnung nicht zurückgewiesen wird.

https://kiteledger.de

#ERechnung #XRechnung #LeitwegID #B2G #Buchhaltung
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Rechnung an eine Behörde? Dann brauchst du oft eine Leitweg-ID. Kurz erklärt. Link im Profil. #ERechnung #XRechnung #LeitwegID #B2G #Freelancer #Buchhaltung
""",
    },
    {
        "folder": "2026-12-24_e-rechnung-handwerk",
        "eyebrow": "HANDWERK",
        "headline": "E-Rechnung im Handwerk.",
        "sub": "Auch Handwerksbetriebe müssen sich auf E-Rechnungen einstellen.",
        "cards": [
            {"title": "Empfangen", "body": "Seit 1.1.2025 muss jeder Betrieb E-Rechnungen empfangen können."},
            {"title": "Ausstellen", "body": "Ab 2027/2028 stufenweise Pflicht im inländischen B2B."},
            {"title": "Einfach starten", "body": "PDF-Rechnung in ZUGFeRD umwandeln – ohne neues System."},
        ],
        "footer": "3 Konvertierungen/Monat kostenlos",
        "instagram_md": """# Instagram

Asset: instagram.png

E-Rechnung im Handwerk – was jetzt wichtig ist:

Empfangen können: seit 1.1.2025 Pflicht für alle Betriebe.
Ausstellen: ab 2027/2028 stufenweise im inländischen B2B.

Du schreibst Rechnungen noch in Word oder Excel?
Dann kannst du deine PDF mit KiteLedger in eine ZUGFeRD-E-Rechnung umwandeln – ohne neues Programm.

3x pro Monat kostenlos. Ohne Registrierung.

Link in der Bio: kiteledger.de

#ERechnung #Handwerk #ZUGFeRD #Handwerker #Buchhaltung #Kleinunternehmen #Selbstständig
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

E-Rechnung im Handwerk: Was Betriebe jetzt wissen sollten.

Seit 1.1.2025 müssen auch Handwerksbetriebe E-Rechnungen empfangen können. Die Ausstellungspflicht im inländischen B2B folgt ab 2027 (über 800.000 € Vorjahresumsatz) bzw. ab 2028 für alle.

Wer weiter mit Word oder Excel arbeitet, kann bestehende PDF-Rechnungen mit KiteLedger in ZUGFeRD (EN 16931) umwandeln – inklusive technischem Prüfbericht.

3 Konvertierungen pro Kalendermonat kostenlos, ohne Registrierung.

https://kiteledger.de

#ERechnung #Handwerk #ZUGFeRD #Kleinunternehmen #Buchhaltung
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
E-Rechnung im Handwerk: empfangen seit 2025, ausstellen ab 2027/2028. So startest du einfach. Link im Profil. #ERechnung #Handwerk #Handwerker #ZUGFeRD #Buchhaltung #Selbstständig
""",
    },
    {
        "folder": "2026-12-25_kleinbetragsrechnung-250",
        "eyebrow": "AUSNAHME",
        "headline": "Kleinbetragsrechnung bis 250 €.",
        "sub": "Für kleine Rechnungen gibt es eine praktische Ausnahme bei der E-Rechnungspflicht.",
        "cards": [
            {"title": "Bis 250 €", "body": "Kleinbetragsrechnungen bis 250 € brutto sind ausgenommen."},
            {"title": "B2B-Pflicht", "body": "Die Ausstellungspflicht gilt sonst stufenweise ab 2027/2028."},
            {"title": "Trotzdem digital", "body": "Du kannst deine PDF trotzdem als ZUGFeRD senden."},
        ],
        "footer": "Bei Unsicherheit: sauber als ZUGFeRD senden",
        "instagram_md": """# Instagram

Asset: instagram.png

Kleinbetragsrechnung bis 250 € – was gilt?

Kleinbetragsrechnungen bis 250 € brutto sind von der E-Rechnungspflicht beim Ausstellen ausgenommen.

Trotzdem wichtig:
- Empfangen können musst du E-Rechnungen seit 1.1.2025.
- Die Ausstellungspflicht im B2B kommt ab 2027/2028 stufenweise.

Wenn du lieber einheitlich arbeiten willst: Wandle deine PDF mit KiteLedger in ZUGFeRD um.

Link in der Bio: kiteledger.de

#ERechnung #Kleinunternehmer #Freiberufler #ZUGFeRD #Buchhaltung #Selbstständig
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Kleinbetragsrechnung bis 250 €: praktische Ausnahme, aber kein Grund zum Abwarten.

Kleinbetragsrechnungen bis 250 € brutto sind beim Ausstellen von der E-Rechnungspflicht ausgenommen. Die Empfangspflicht gilt seit 1.1.2025 trotzdem für alle Unternehmen.

Für das inländische B2B gilt außerdem: Ausstellungspflicht ab 2027 für Unternehmen mit mehr als 800.000 € Vorjahresumsatz, ab 2028 für alle.

Wer einheitlich arbeiten möchte, kann PDF-Rechnungen mit KiteLedger in ZUGFeRD (EN 16931) umwandeln.

https://kiteledger.de

#ERechnung #ZUGFeRD #Freiberufler #Kleinunternehmen #Buchhaltung
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Kleinbetragsrechnung bis 250 €? Dafür gibt es eine Ausnahme. Kurz erklärt. Link im Profil. #ERechnung #Freelancer #Buchhaltung #ZUGFeRD #Selbstständig
""",
    },
    {
        "folder": "2026-12-26_pruefbericht-was-steht-drin",
        "eyebrow": "PRÜFBERICHT",
        "headline": "Was steht im Prüfbericht?",
        "sub": "Der Prüfbericht zeigt, ob deine E-Rechnung technisch sauber aufgebaut ist.",
        "cards": [
            {"title": "Format & Profil", "body": "Ist es ZUGFeRD/Factur-X und welches Profil wurde erkannt?"},
            {"title": "Pflichtfelder", "body": "Fehlen Angaben, die für EN 16931 nötig sind?"},
            {"title": "Summen", "body": "Passen Netto, Steuer und Brutto zusammen?"},
        ],
        "footer": "Prüfen vor dem Versand: kiteledger.de",
        "instagram_md": """# Instagram

Asset: instagram.png

Was steht im Prüfbericht von KiteLedger?

1. Format und Profil
   Wurde ZUGFeRD/Factur-X erkannt? Welches Profil?

2. Pflichtfelder
   Fehlen Angaben, die für EN 16931 wichtig sind?

3. Summen
   Passen Netto, Steuer und Brutto zusammen?

So siehst du vor dem Versand, ob die E-Rechnung technisch passt.

Link in der Bio: kiteledger.de

#ERechnung #ZUGFeRD #XRechnung #Prüfbericht #Buchhaltung #Freiberufler #Selbstständig
""",
        "linkedin_md": """# LinkedIn

Asset: linkedin.png

Was steht im Prüfbericht einer E-Rechnung?

Bei KiteLedger siehst du nach dem Hochladen:
- Format und Profil (z. B. ZUGFeRD/Factur-X, EN 16931)
- Pflichtfelder: fehlen wichtige Angaben?
- Summenprüfung: stimmen Netto, Steuer und Brutto?

Geprüft wird die XML gegen XSD und Schematron. Eine unabhängige PDF/A-3-Konformitätsprüfung gibt es nicht.

So kannst du Fehler vor dem Versand finden.

https://kiteledger.de

#ERechnung #ZUGFeRD #EN16931 #Buchhaltung #Freiberufler
""",
        "tiktok_md": """# TikTok

Asset: tiktok.mp4 (10s still + music from agents/music/track-01.mp3)

Caption:
Was zeigt der Prüfbericht bei einer E-Rechnung? Format, Pflichtfelder, Summen. Link im Profil. #ERechnung #ZUGFeRD #Buchhaltung #Freelancer #Selbstständig
""",
    },
]


def main():
    # self-check
    for p in POSTS:
        blob = json.dumps(p, ensure_ascii=False)
        bad = re.findall(r'[A-Za-zÄÖÜäöüß]\?[A-Za-zÄÖÜäöüß]', blob)
        if bad:
            print('BAD SOURCE', p['folder'], bad[:5])
            return 2
    for p in POSTS:
        d = BASE / p["folder"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "instagram.md").write_text(p["instagram_md"], encoding="utf-8")
        (d / "linkedin.md").write_text(p["linkedin_md"], encoding="utf-8")
        (d / "tiktok.md").write_text(p["tiktok_md"], encoding="utf-8")
        make_instagram(p).save(d / "instagram.png", "PNG", optimize=True)
        make_linkedin(p).save(d / "linkedin.png", "PNG", optimize=True)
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
                "Empfangspflicht seit 1.1.2025; Ausstellungspflicht B2B >800.000 € Vorjahresumsatz 2027, alle 2028",
                "Kleinunternehmer § 19 UStG: Empfang ja, Ausstellung ausgenommen",
                "Aufbewahrung 8 Jahre im Originalformat (§ 147 AO, § 14b UStG)",
                "DATEV-CSV SKR03/SKR04 auch im kostenlosen Plan",
                "Leitweg-ID bei XRechnung an öffentliche Auftraggeber (B2G)",
                "Kleinbetragsrechnungen bis 250 € brutto beim Ausstellen ausgenommen"
            ],
            "status": "ready"
        }
        (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("done", p["folder"])

if __name__ == '__main__':
    raise SystemExit(main())
