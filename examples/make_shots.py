#!/usr/bin/env python3
"""Generate the placeholder EXAMPLE screenshots used by the demo reel.

These are Pillow-drawn fake app screens, clearly labelled EXAMPLE, so the
demo renders anywhere with no real product assets. In real use, replace
them with real screenshots of your own product (see skills/reel-capture).

    python3 examples/make_shots.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 900, 1500
LIME = (163, 230, 53)
DARK = (18, 22, 18)
CARD = (255, 255, 255)
MUTED = (110, 118, 110)


def font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/",
                 "/usr/share/fonts/truetype/liberation/"):
        path = base + name.replace("DejaVuSans", "LiberationSans")
        try:
            return ImageFont.truetype(base + name, size)
        except OSError:
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def screen(title, subtitle):
    img = Image.new("RGB", (W, H), (244, 247, 240))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 210], fill=DARK)
    d.ellipse([56, 56, 140, 140], fill=LIME)
    d.text((74, 72), "T", font=font(52), fill=DARK)
    d.text((168, 62), title, font=font(54), fill=(255, 255, 255))
    d.text((170, 132), subtitle, font=font(34, bold=False),
           fill=(200, 210, 198))
    # EXAMPLE watermark strip: these are placeholders, not a real app.
    d.rectangle([0, H - 84, W, H], fill=LIME)
    label = "EXAMPLE SCREENSHOT"
    tw = d.textlength(label, font=font(38))
    d.text(((W - tw) / 2, H - 64), label, font=font(38), fill=DARK)
    return img, d


def card(d, y, heading, body, accent=LIME, checked=False):
    d.rounded_rectangle([56, y, W - 56, y + 190], radius=28, fill=CARD,
                        outline=(222, 228, 218), width=3)
    d.ellipse([92, y + 58, 166, y + 132],
              fill=accent if checked else (255, 255, 255),
              outline=accent, width=5)
    if checked:
        d.line([108, y + 96, 126, y + 114], fill=DARK, width=9)
        d.line([126, y + 114, 152, y + 76], fill=DARK, width=9)
    d.text((200, y + 40), heading, font=font(44), fill=DARK)
    d.text((200, y + 104), body, font=font(34, bold=False), fill=MUTED)


def shot1():
    img, d = screen("TaskFlow", "Today, planned in seconds")
    d.text((56, 268), "Good morning", font=font(58), fill=DARK)
    d.text((56, 344), "3 tasks left today", font=font(36, bold=False),
           fill=MUTED)
    card(d, 440, "Design the landing page", "9:00 AM - High priority",
         checked=True)
    card(d, 676, "Reply to client emails", "11:30 AM - 15 minutes")
    card(d, 912, "Ship the new release", "4:00 PM - With the team")
    d.rounded_rectangle([56, 1160, W - 56, 1290], radius=65, fill=DARK)
    label = "+  Add a task"
    tw = d.textlength(label, font=font(44))
    d.text(((W - tw) / 2, 1200), label, font=font(44), fill=LIME)
    return img


def shot2():
    img, d = screen("TaskFlow", "One tap to add")
    d.text((56, 268), "New task", font=font(58), fill=DARK)
    d.rounded_rectangle([56, 380, W - 56, 540], radius=28, fill=CARD,
                        outline=LIME, width=5)
    d.text((92, 416), "Record the promo reel", font=font(44), fill=DARK)
    d.text((92, 478), "Tomorrow, 10:00 AM", font=font(34, bold=False),
           fill=MUTED)
    for i, (label, active) in enumerate(
            [("Low", False), ("Medium", True), ("High", False)]):
        x = 56 + i * 268
        d.rounded_rectangle([x, 600, x + 244, 712], radius=56,
                            fill=LIME if active else CARD,
                            outline=(222, 228, 218), width=3)
        tw = d.textlength(label, font=font(38))
        d.text((x + (244 - tw) / 2, 632), label, font=font(38), fill=DARK)
    card(d, 790, "Smart reminder", "Nudges you before it is due",
         checked=True)
    d.rounded_rectangle([56, 1060, W - 56, 1190], radius=65, fill=LIME)
    label = "Save task"
    tw = d.textlength(label, font=font(46))
    d.text(((W - tw) / 2, 1102), label, font=font(46), fill=DARK)
    return img


def shot3():
    img, d = screen("TaskFlow", "Your week at a glance")
    d.text((56, 268), "This week", font=font(58), fill=DARK)
    d.text((56, 344), "18 of 21 tasks done", font=font(36, bold=False),
           fill=MUTED)
    bars = [0.55, 0.8, 0.45, 0.95, 0.7, 0.35, 0.6]
    days = ["M", "T", "W", "T", "F", "S", "S"]
    base_y = 980
    for i, (value, day) in enumerate(zip(bars, days)):
        x = 84 + i * 108
        h = int(420 * value)
        d.rounded_rectangle([x, base_y - h, x + 64, base_y], radius=18,
                            fill=LIME if value > 0.75 else (196, 222, 170))
        d.text((x + 16, base_y + 24), day, font=font(36), fill=MUTED)
    d.rounded_rectangle([56, 1100, W - 56, 1290], radius=28, fill=DARK)
    d.text((92, 1136), "Streak: 6 days", font=font(46), fill=LIME)
    d.text((92, 1204), "Keep it going tomorrow", font=font(34, bold=False),
           fill=(220, 228, 218))
    return img


def main():
    shots = HERE / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    for name, maker in [("shot1.png", shot1), ("shot2.png", shot2),
                        ("shot3.png", shot3)]:
        path = shots / name
        maker().save(path)
        print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
