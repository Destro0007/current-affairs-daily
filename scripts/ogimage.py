"""1200x630 share card per day, so WhatsApp/Telegram previews show the date and top headlines."""
import os

from PIL import Image, ImageDraw, ImageFont

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
PAPER, INK, SAFF, SUN, CARD, GREEN = "#f8f3e8", "#221c15", "#e0661b", "#f2a541", "#fffdf7", "#12664f"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def wrap(draw, text, f, width, max_lines):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=f) <= width:
            cur = test
        else:
            lines.append(cur)
            cur = w
        if len(lines) == max_lines:
            break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and " ".join(lines) != text:
        while draw.textlength(lines[-1] + "…", font=f) > width and " " in lines[-1]:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] += "…"
    return lines


def make_og(dg, path):
    import datetime as dt
    d = dt.date.fromisoformat(dg["date"])
    im = Image.new("RGB", (1200, 630), PAPER)
    dr = ImageDraw.Draw(im)
    # sunrise in the corner
    for r, c in ((300, "#f7d9a3"), (230, SUN)):
        dr.ellipse((1200 - r, 630 - r, 1200 + r, 630 + r), fill=c)
    # calendar leaf
    dr.rounded_rectangle((60, 70, 300, 360), 22, fill=CARD, outline=INK, width=6)
    dr.rounded_rectangle((60, 70, 300, 140), 22, fill=SAFF, outline=INK, width=6)
    dr.rectangle((63, 120, 297, 140), fill=SAFF)
    dr.line((60, 140, 300, 140), fill=INK, width=6)
    for x in (110, 250):
        dr.rounded_rectangle((x - 9, 50, x + 9, 95), 9, fill=INK)
    dr.text((180, 112), d.strftime("%b %Y").upper(), font=font("DejaVuSans-Bold.ttf", 32), fill="#ffffff", anchor="mm")
    dr.text((180, 238), str(d.day), font=font("DejaVuSerif-Bold.ttf", 130), fill=INK, anchor="mm")
    dr.text((180, 330), d.strftime("%A").upper(), font=font("DejaVuSans.ttf", 24), fill="#5d5346", anchor="mm")
    # headline block
    dr.text((350, 70), "DAILY CURRENT AFFAIRS", font=font("DejaVuSans-Bold.ttf", 30), fill=SAFF)
    dr.text((350, 112), dg["nice"], font=font("DejaVuSerif-Bold.ttf", 58), fill=INK)
    y = 205
    f = font("DejaVuSans.ttf", 28)
    for n, it in enumerate(dg["top5"][:3], 1):
        lines = wrap(dr, it["title"], f, 760, 2)
        dr.ellipse((350, y + 2, 384, y + 36), fill=INK)
        dr.text((367, y + 19), str(n), font=font("DejaVuSans-Bold.ttf", 22), fill="#ffffff", anchor="mm")
        for ln in lines:
            dr.text((400, y), ln, font=f, fill=INK)
            y += 36
        y += 14
    # footer pills
    dr.rounded_rectangle((60, 520, 470, 585), 16, fill=GREEN)
    dr.text((265, 552), "FREE PDF + 10-Q QUIZ", font=font("DejaVuSans-Bold.ttf", 30), fill="#ffffff", anchor="mm")
    dr.text((500, 540), "UPSC · SSC · Banking · Railways · State PSC", font=font("DejaVuSans-Bold.ttf", 24), fill=INK)
    dr.text((500, 572), "Roz Current Affairs", font=font("DejaVuSerif-Bold.ttf", 22), fill="#5d5346")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)
