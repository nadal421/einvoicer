import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\Administrator\Desktop\Work\X\social-autopilot"
READY = os.path.join(ROOT, "ready-to-post")
BUILD = os.path.join(ROOT, "build", "posts-next.json")
MUSIC_A = r"C:\Users\Administrator\Desktop\Work\X\agents\music\track-01.mp3"
MUSIC_B = r"C:\Users\Administrator\Desktop\Work\X\agents\music\track-02.mp3"
FONT = r"C:\Windows\Fonts\arial.ttf"
FONTB = r"C:\Windows\Fonts\arialbd.ttf"

NAVY = "#0B1F3A"
TEAL = "#14B8A6"
TEAL_LIGHT = "#2DD4BF"
WHITE = "#FFFFFF"
SLATE = "#334155"


def font(size, bold=False):
    try:
        return ImageFont.truetype(FONTB if bold else FONT, size)
    except Exception:
        return ImageFont.load_default()


def _split_long_word(draw, word, fnt, max_w):
    # simple char-based split for long German words/compounds
    if draw.textlength(word, font=fnt) <= max_w:
        return [word]
    parts = []
    cur = ""
    for ch in word:
        test = cur + ch
        if cur and draw.textlength(test + "-", font=fnt) > max_w:
            parts.append(cur + "-")
            cur = ch
        else:
            cur = test
    if cur:
        parts.append(cur)
    return parts or [word]


def wrap(draw, text, fnt, max_w):
    raw = text.replace("\n", " \n ").split()
    words = []
    for w in raw:
        if w == "\n":
            words.append(w)
        else:
            words.extend(_split_long_word(draw, w, fnt, max_w))
    lines = []
    line = ""
    for w in words:
        if w == "\n":
            if line:
                lines.append(line)
            lines.append("")
            line = ""
            continue
        t = (line + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            line = t
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines or [""]


def measure_bullets(draw, bullets, fnt, max_w, line_h, gap):
    h = 0
    for b in bullets:
        lines = wrap(draw, b, fnt, max_w)
        h += len(lines) * line_h + gap
    return max(0, h - gap)


def draw_bullets(draw, bullets, x_text, x_dot, top_y, fnt, max_w, line_h, gap):
    y = top_y
    for b in bullets:
        lines = wrap(draw, b, fnt, max_w)
        dcy = y + line_h // 2
        draw.ellipse([x_dot, dcy - 8, x_dot + 16, dcy + 8], fill=TEAL)
        for j, ln in enumerate(lines):
            draw.text((x_text, y), ln, font=fnt, fill=NAVY if j == 0 else SLATE)
            y += line_h
        y += gap
    return y


def make_image(size, out_path, eyebrow, headline, sub, bullets, tip=None, footer="3×/Monat kostenlos · Ohne Registrierung · kiteledger.de"):
    W, H = size
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    is_landscape = W > H
    is_story = H >= 1800
    margin = 70
    content_w = W - margin * 2

    d.rectangle([0, 0, W, 10], fill=TEAL)

    kf = font(26 if not is_landscape else 22, True)
    kw = d.textlength(eyebrow, font=kf)
    kx, ky = margin, 56 if not is_landscape else 34
    pad_x, pad_y = 22, 10
    pill_h = 26 + pad_y * 2
    d.rounded_rectangle([kx, ky, kx + kw + pad_x * 2, ky + pill_h], radius=28, fill=TEAL)
    d.text((kx + pad_x, ky + pad_y - 2), eyebrow, font=kf, fill=NAVY)

    hy = ky + pill_h + 30
    h_size = 68 if is_story else (62 if not is_landscape else 46)
    hf = font(h_size, True)
    h_line_h = int(h_size * 1.14)
    for part in headline.split("\n"):
        for ln in wrap(d, part, hf, content_w):
            d.text((margin, hy), ln, font=hf, fill=WHITE)
            hy += h_line_h

    s_size = 32 if not is_landscape else 24
    sf = font(s_size, False)
    sy = hy + 10
    s_line_h = int(s_size * 1.35)
    for ln in wrap(d, sub, sf, content_w):
        d.text((margin, sy), ln, font=sf, fill="#CFE7E2")
        sy += s_line_h

    # bullet sizing: start at 40, shrink if needed
    b_size = 40 if not is_landscape else 28
    min_b = 30 if not is_landscape else 22
    text_x = margin + 78
    dot_x = margin + 34
    bullet_max_w = W - margin - text_x - 20
    footer_y = H - 82
    max_card_bottom = footer_y - 24

    chosen = None
    for size_try in range(b_size, min_b - 1, -2):
        bf = font(size_try, False)
        b_line_h = int(size_try * 1.35)
        b_gap = 22 if not is_landscape else 12
        bullets_h = measure_bullets(d, bullets, bf, bullet_max_w, b_line_h, b_gap)
        card_pad_top = 30
        card_pad_bottom = 30
        card_top = sy + 24
        card_bottom = card_top + card_pad_top + bullets_h + card_pad_bottom
        if card_bottom <= max_card_bottom:
            chosen = (size_try, bf, b_line_h, b_gap, card_top, card_bottom, card_pad_top)
            break
    if not chosen:
        size_try = min_b
        bf = font(size_try, False)
        b_line_h = int(size_try * 1.3)
        b_gap = 10
        bullets_h = measure_bullets(d, bullets, bf, bullet_max_w, b_line_h, b_gap)
        card_pad_top = 24
        card_pad_bottom = 24
        card_top = sy + 20
        card_bottom = min(card_top + card_pad_top + bullets_h + card_pad_bottom, max_card_bottom)
        chosen = (size_try, bf, b_line_h, b_gap, card_top, card_bottom, card_pad_top)

    _, bf, b_line_h, b_gap, card_top, card_bottom, card_pad_top = chosen

    d.rounded_rectangle([margin - 10, card_top, W - margin + 10, card_bottom], radius=28, fill=WHITE)
    draw_bullets(d, bullets, text_x, dot_x, card_top + card_pad_top, bf, bullet_max_w, b_line_h, b_gap)

    # tip line to fill lower third / add value
    tip_text = tip or "Tipp: Quelle prüfen und nur belegte Fakten nutzen."
    tf = font(24 if not is_landscape else 20, False)
    tip_y = card_bottom + 22
    if tip_y + 40 < footer_y:
        # small accent line + tip
        d.rectangle([margin, tip_y + 2, margin + 6, tip_y + 30], fill=TEAL)
        tip_max = W - margin * 2 - 24
        tip_lines = wrap(d, tip_text, tf, tip_max)
        ty = tip_y
        for ln in tip_lines[:2]:
            d.text((margin + 18, ty), ln, font=tf, fill="#CFE7E2")
            ty += 30

    ff = font(24, False)
    d.text((margin, H - 82), footer, font=ff, fill="#B7D4CC")
    d.text((W - margin, H - 82), "kiteledger.de", font=font(28, True), fill=TEAL_LIGHT, anchor="ra")
    d.rectangle([0, H - 10, W, H], fill=TEAL)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, format="PNG")


def make_video(png_path, mp4_path, music_path):
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", png_path, "-i", music_path,
        "-t", "10",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        mp4_path,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0, (r.stderr[-500:] if r.returncode != 0 else "")


def cleanup_folder(folder):
    keep = {
        "instagram.png", "linkedin.png", "tiktok.mp4", "tiktok-bg.png",
        "instagram.md", "linkedin.md", "tiktok.md", "meta.json",
    }
    for name in os.listdir(folder):
        if name not in keep:
            try:
                os.remove(os.path.join(folder, name))
            except IsADirectoryError:
                pass


def main():
    posts = json.load(open(BUILD, "r", encoding="utf-8"))
    for idx, p in enumerate(posts):
        folder = os.path.join(READY, p["folder"])
        os.makedirs(folder, exist_ok=True)

        ig = os.path.join(folder, "instagram.png")
        li = os.path.join(folder, "linkedin.png")
        tt_bg = os.path.join(folder, "tiktok-bg.png")
        tt = os.path.join(folder, "tiktok.mp4")
        tip = p.get("tip")

        make_image((1080, 1350), ig, p["eyebrow"], p["headline"], p["sub"], p["bullets"], tip=tip)
        make_image((1200, 627), li, p["eyebrow"], p["headline"], p["sub"], p["bullets"][:3], tip=tip)
        make_image((1080, 1920), tt_bg, p["eyebrow"], p["headline"], p["sub"], p["bullets"], tip=tip, footer="kiteledger.de · 3×/Monat kostenlos")

        music = MUSIC_A if idx % 2 == 0 else MUSIC_B
        ok, err = make_video(tt_bg, tt, music)

        open(os.path.join(folder, "instagram.md"), "w", encoding="utf-8", newline="\n").write(
            f"# Instagram\n\nAsset: instagram.png\n\n{p['instagram']}\n"
        )
        open(os.path.join(folder, "linkedin.md"), "w", encoding="utf-8", newline="\n").write(
            f"# LinkedIn\n\nAsset: linkedin.png\n\n{p['linkedin']}\n"
        )
        open(os.path.join(folder, "tiktok.md"), "w", encoding="utf-8", newline="\n").write(
            f"# TikTok\n\nAsset: tiktok.mp4 (10s still + Musik)\n\nCaption:\n{p['tiktok']}\n"
        )

        meta = {
            "date": p["date"],
            "topic": p["topic"],
            "facts_used": p["facts"],
            "status": p.get("status", "ready"),
            "assets": {"instagram": "instagram.png", "linkedin": "linkedin.png", "tiktok": "tiktok.mp4"},
        }
        open(os.path.join(folder, "meta.json"), "w", encoding="utf-8", newline="\n").write(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n"
        )

        cleanup_folder(folder)
        print(("OK" if ok else "VIDEO_ERR") + " " + p["folder"])
        if err:
            print(err)


if __name__ == "__main__":
    main()
