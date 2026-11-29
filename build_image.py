#!/usr/bin/env python3
"""Build entry.png for news-image-20261129: one image summing up the
world's news of Sunday 29 November 2026.

Fresh layout for this day (written from scratch in this session):
  masthead with paper name + date rule
  full-width lead photo banner (Spain votes) with headline band below
  two photo-top cards (Taiwan results, Israel unity talks)
  three photo-top cards (Houthi missiles, Kunar toll, Davis Cup)
  navy ALSO band with four single-line items

Photos come from assets/entry-source.png, a fresh AI-generated 3x2
collage made in this session (cells re-measured from that image).
All text is re-typeset in Noto Sans Condensed. Every text block is
auto-fit and asserted to stay inside its band: the build fails
rather than letting text overflow or bleed.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "assets", "entry-source.png")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 26          # outer margin
GAP = 14             # gap between cards
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (20, 36, 61)
GREY = (110, 110, 110)
RULE = (200, 200, 200)

FONT_DIR = "/usr/share/fonts/truetype/noto"
BOLD = os.path.join(FONT_DIR, "NotoSans-CondensedBold.ttf")
REG = os.path.join(FONT_DIR, "NotoSans-Condensed.ttf")
MED = os.path.join(FONT_DIR, "NotoSans-CondensedMedium.ttf")

# Cell bounds measured from THIS source image with a uniform-grey scan:
# rows (0,19) (630,649) (1260,1279); cols (0,20) (630,649) (1271,1289) (1900,1919)
CELLS = {
    "spain":   (21, 20, 629, 629),    # top left: Madrid voters queue
    "taiwan":  (650, 20, 1270, 629),  # top middle: ballot counting
    "israel":  (1290, 20, 1899, 629), # top right: Knesset at dusk
    "riyadh":  (21, 650, 629, 1259),  # bottom left: Riyadh night, missile streak
    "kunar":   (650, 650, 1270, 1259),# bottom middle: school rescue
    "tennis":  (1290, 650, 1899, 1259),# bottom right: tennis celebration
}


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines, each fitting `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, fnt_path, size, width, max_lines, min_size=10):
    """Shrink font until text wraps into <= max_lines within width.
    Raises if it still does not fit at min_size."""
    while size >= min_size:
        fnt = font(fnt_path, size)
        lines = wrap(draw, text, fnt, width)
        if len(lines) <= max_lines and all(
            draw.textlength(l, font=fnt) <= width for l in lines
        ):
            return fnt, lines
        size -= 1
    raise AssertionError(f"text does not fit in {max_lines} lines: {text!r}")


def draw_lines(draw, lines, fnt, x, y, color, leading):
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=fnt, fill=color)
    return y + len(lines) * leading


def crop_band(src, key, tw, th, vcenter=0.5):
    """Crop cell `key` to a horizontal band of aspect tw:th, centred
    vertically at vcenter (0..1), then resize to tw x th."""
    x0, y0, x1, y1 = CELLS[key]
    cw, ch = x1 - x0, y1 - y0
    band_h = int(cw * th / tw)
    assert band_h <= ch, f"band too tall for {key}"
    cy = int(y0 + (ch - band_h) * vcenter)
    return src.crop((x0, cy, x1, cy + band_h)).resize((tw, th), Image.LANCZOS)


def build():
    src = Image.open(SRC).convert("RGB")
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    content_w = W - 2 * MARGIN
    x0 = MARGIN

    # ---- Masthead: paper name, rule, dateline ----
    name_f = font(BOLD, 64)
    name = "THE SUNDAY GLOBE"
    nw = d.textlength(name, font=name_f)
    d.text(((W - nw) / 2, 6), name, font=name_f, fill=INK)
    d.rectangle([x0, 78, W - MARGIN, 81], fill=INK)
    date_f = font(BOLD, 22)
    d.text((x0, 86), "SUNDAY, 29 NOVEMBER 2026", font=date_f, fill=RED)
    tag_f = font(REG, 20)
    tag = "THE WORLD IN ONE PICTURE"
    d.text((W - MARGIN - d.textlength(tag, font=tag_f), 87), tag,
           font=tag_f, fill=GREY)
    masthead_bottom = 112

    # ---- Lead: full-width photo banner + headline band ----
    lead_y = masthead_bottom
    lead_h = 248
    img.paste(crop_band(src, "spain", content_w, lead_h, vcenter=0.42),
              (x0, lead_y))
    d.rectangle([x0, lead_y, W - MARGIN, lead_y + lead_h], outline=RULE, width=1)
    hy = lead_y + lead_h + 10
    kick_f = font(BOLD, 19)
    d.text((x0, hy), "SPAIN DECIDES  \u00b7  SNAP ELECTION", font=kick_f, fill=RED)
    head_f, head_lines = fit_text(d, "SPAIN VOTES TODAY", BOLD, 52,
                                  content_w, 1)
    assert len(head_lines) == 1, "lead headline must be one line"
    hy = draw_lines(d, head_lines, head_f, x0, hy + 26, INK, 56)
    sub_f, sub_lines = fit_text(
        d,
        "38.6 million Spaniards choose a new parliament \u2014 polls put the "
        "conservative PP ahead, with the far-right Vox poised to enter "
        "government for the first time.",
        REG, 21, content_w, 2)
    hy = draw_lines(d, sub_lines, sub_f, x0, hy + 2, (40, 40, 40), 24)
    assert hy <= 540, f"lead band overflow: ends at {hy}"
    d.line([x0, 544, W - MARGIN, 544], fill=INK, width=2)
    row_a_y = 558

    # ---- Row A: two photo-top cards ----
    card_w = (content_w - GAP) // 2
    row_a_h = 180
    photo_h_a = 96
    stories_a = [
        ("taiwan", "TAIWAN: KMT HOLDS, DPP SURGES",
         "KMT takes 11 of 22 mayoral posts; the DPP wins 10 \u2014 and voters "
         "back nuclear power, 62% to 38%."),
        ("israel", "ISRAEL UNITY TALKS OPEN",
         "Netanyahu offers rival Eisenkot the first turn as PM; the two "
         "meet on Sunday morning."),
    ]
    for i, (key, headline, sub) in enumerate(stories_a):
        cx = x0 + i * (card_w + GAP)
        img.paste(crop_band(src, key, card_w, photo_h_a, vcenter=0.45),
                  (cx, row_a_y))
        d.rectangle([cx, row_a_y, cx + card_w, row_a_y + photo_h_a],
                    outline=RULE, width=1)
        ty = row_a_y + photo_h_a + 6
        hf, hlines = fit_text(d, headline, BOLD, 26, card_w, 1)
        ty = draw_lines(d, hlines, hf, cx, ty, INK, 30)
        sf, slines = fit_text(d, sub, REG, 17, card_w, 2)
        ty = draw_lines(d, slines, sf, cx, ty + 1, (40, 40, 40), 21)
        assert ty <= row_a_y + row_a_h, f"row A card {i} overflow: {ty}"
    row_b_y = row_a_y + row_a_h + GAP

    # ---- Row B: three photo-top cards ----
    card_w_b = (content_w - 2 * GAP) // 3
    row_b_h = 156
    photo_h_b = 72
    stories_b = [
        ("riyadh", "MISSILES AIMED AT RIYADH",
         "Saudi defences stop a cruise missile overnight; Houthis claim "
         "airport and refinery hits."),
        ("kunar", "SCHOOL BLAST TOLL RISES TO 10",
         "110 hurt, most of them children, in the blast beside a school "
         "in Asadabad."),
        ("tennis", "SPAIN INTO DAVIS CUP FINAL",
         "Alcaraz powers Spain past Britain 2\u20130 in Bologna; the final "
         "is next."),
    ]
    for i, (key, headline, sub) in enumerate(stories_b):
        cx = x0 + i * (card_w_b + GAP)
        img.paste(crop_band(src, key, card_w_b, photo_h_b, vcenter=0.45),
                  (cx, row_b_y))
        d.rectangle([cx, row_b_y, cx + card_w_b, row_b_y + photo_h_b],
                    outline=RULE, width=1)
        ty = row_b_y + photo_h_b + 5
        hf, hlines = fit_text(d, headline, BOLD, 20, card_w_b, 2)
        ty = draw_lines(d, hlines, hf, cx, ty, INK, 22)
        sf, slines = fit_text(d, sub, REG, 15, card_w_b, 2)
        ty = draw_lines(d, slines, sf, cx, ty + 1, (40, 40, 40), 17)
        assert ty <= row_b_y + row_b_h, f"row B card {i} overflow: {ty}"
    also_y = row_b_y + row_b_h + GAP

    # ---- ALSO band: navy, 2x2 single-line items ----
    also_h = H - MARGIN - also_y
    assert also_h >= 76, f"ALSO band too short: {also_h}"
    d.rectangle([x0, also_y, W - MARGIN, also_y + also_h], fill=NAVY)
    title_f = font(BOLD, 19)
    d.text((x0 + 14, also_y + 8), "ALSO TODAY", font=title_f, fill=(255, 255, 255))
    items = [
        "France: far-right vigilantes fuel unrest",
        "Macy\u2019s 100th parade, a day late, steps off",
        "Trump-backed WLFI token halves overnight",
        "Black Friday shoppers spend big on tech",
    ]
    item_f = font(REG, 16)
    col_w = (content_w - 28 - 20) // 2
    for i, item in enumerate(items):
        ix = x0 + 14 + (i % 2) * (col_w + 20)
        iy = also_y + 33 + (i // 2) * 22
        assert d.textlength(item, font=item_f) <= col_w, \
            f"ALSO item too long: {item!r}"
        d.text((ix, iy), "\u2022  " + item, font=item_f, fill=(235, 235, 235))

    img.save(OUT, "PNG", optimize=True)
    verify()


def verify():
    im = Image.open(OUT)
    assert im.size == (1024, 1024), f"bad size {im.size}"
    size = os.path.getsize(OUT)
    assert size <= 1048576, f"over 1 MiB: {size}"
    h = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print(f"entry.png: {im.size[0]}x{im.size[1]}, {size} bytes, sha256 {h}")


if __name__ == "__main__":
    build()
