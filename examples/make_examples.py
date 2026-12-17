#!/usr/bin/env python3
"""Generate the synthetic example images in this folder.

All data is fictional ("ALEX EXAMPLE", ID 0000-0000). No real personal
data is used. Run:  python examples/make_examples.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    try:
        return ImageFont.truetype(BOLD if bold else FONT, size)
    except OSError:
        return ImageFont.load_default()


def card_front():
    im = Image.new("RGB", (856, 540), (238, 244, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 856, 96], fill=(27, 58, 92))
    d.text((36, 26), "SAMPLE ID CARD", font=font(42, True), fill="white")
    d.rectangle([36, 140, 236, 400], outline=(27, 58, 92), width=4)
    d.ellipse([86, 180, 186, 280], fill=(150, 175, 200))
    d.pieslice([56, 270, 216, 430], 180, 360, fill=(150, 175, 200))
    d.text((64, 420), "PHOTO", font=font(28, True), fill=(27, 58, 92))
    lines = [("Name:", "ALEX EXAMPLE"), ("ID No:", "0000-0000"),
             ("Date of Birth:", "01 Jan 2000"), ("Address:", "123 Sample Street"),
             ("", "Example Town")]
    y = 150
    for label, value in lines:
        if label:
            d.text((280, y), label, font=font(30, True), fill=(27, 58, 92))
        d.text((520, y), value, font=font(30), fill=(30, 30, 30))
        y += 56
    d.text((36, 486), "FICTIONAL SAMPLE - NOT A REAL DOCUMENT",
           font=font(24, True), fill=(180, 40, 40))
    return im


def card_back():
    im = Image.new("RGB", (856, 540), (245, 245, 240))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 40, 856, 120], fill=(40, 40, 40))
    d.text((36, 160), "SAMPLE CARD - BACK", font=font(38, True), fill=(27, 58, 92))
    d.text((36, 230), "If found, please return to Example Town office.",
           font=font(28), fill=(30, 30, 30))
    d.text((36, 280), "Card No: 0000-0000", font=font(28), fill=(30, 30, 30))
    x = 36
    widths = [6, 2, 10, 3, 4, 12, 2, 6, 3, 9, 2, 5, 11, 3, 6, 2, 8, 4, 3, 10]
    for w in widths * 3:
        d.rectangle([x, 360, x + w, 460], fill=(20, 20, 20))
        x += w + 5
    d.text((36, 486), "FICTIONAL SAMPLE - NOT A REAL DOCUMENT",
           font=font(24, True), fill=(180, 40, 40))
    return im


def page_document():
    im = Image.new("RGB", (900, 1273), (232, 232, 228))  # greyish white paper
    d = ImageDraw.Draw(im)
    d.text((80, 80), "SAMPLE CERTIFICATE", font=font(46, True), fill=(27, 58, 92))
    d.line([80, 160, 820, 160], fill=(27, 58, 92), width=4)
    body = ["This is to certify that", "", "ALEX EXAMPLE", "",
            "has completed the Sample Course", "with a fictional result.",
            "", "Date: 01 January 2026", "", "Signed: ______________",
            "Example Institute"]
    y = 240
    for line in body:
        d.text((80, y), line, font=font(34), fill=(35, 35, 35))
        y += 64
    d.ellipse([620, 980, 800, 1160], outline=(180, 40, 40), width=5)
    d.text((648, 1048), "SAMPLE", font=font(32, True), fill=(180, 40, 40))
    return im


def on_table(doc, bg, angle, canvas=(1200, 900)):
    table = Image.new("RGB", canvas, bg)
    rotated = doc.rotate(angle, expand=True, fillcolor=bg)
    x = (canvas[0] - rotated.width) // 2
    y = (canvas[1] - rotated.height) // 2
    table.paste(rotated, (x, y))
    return table


def main():
    on_table(card_front(), (38, 92, 92), 3).save(HERE / "sample-id-front.jpg", quality=88)
    on_table(card_back(), (92, 64, 38), -2).save(HERE / "sample-id-back.jpg", quality=88)
    on_table(page_document(), (60, 60, 70), 1.5, canvas=(1100, 1500)).save(
        HERE / "sample-page.jpg", quality=88)
    print("wrote sample-id-front.jpg, sample-id-back.jpg, sample-page.jpg")


if __name__ == "__main__":
    main()
