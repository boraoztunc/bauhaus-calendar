"""Back cover: the Bauhaus building today, with an info box that mirrors the front cover."""
import pymupdf as fitz

from common import A3, ROOT, SANS_B, WHITE, XS, fontname

BARLOW_M = str(ROOT / "fonts" / "BarlowCondensed-Medium.ttf")
BARLOW_SB = str(ROOT / "fonts" / "BarlowCondensed-SemiBold.ttf")
PHOTO = ROOT / "assets" / "back-cover.jpg"

# Front-cover box metrics (measured from the template)
BOX_TOP, BOX_BOTTOM = 1077.0, 1127.1
MIN_CELL = 102.1
LABEL_BASE, LABEL_CAP = 1094.0, 6.8
VALUE_BASE, VALUE_CAP = 1116.0, 16.2
PAD_LABEL, PAD_VALUE = 11.6, 12.4
CAP_EM = 0.70  # Barlow Condensed cap height


def add(doc, year):
    W, H = A3
    page = doc.new_page(width=W, height=H)

    # full-bleed photo, anchored to the top (the ground at the bottom is cropped)
    pix = fitz.Pixmap(str(PHOTO))
    h = W * pix.height / pix.width
    page.insert_image(fitz.Rect(0, 0, W, h), filename=str(PHOTO))

    # short caption, left edge on the calendar grid like the month captions
    cap = 11.6 / 0.72
    for i, line in enumerate(("Bauhaus Dessau,", "a century on.")):
        page.insert_text((XS[0], 128 + i * 21), line, fontsize=cap, fontname=fontname(SANS_B),
                         fontfile=SANS_B, color=WHITE)

    # info box in the cover's style
    cells = [("Design", "Nirmata Studio"), ("Download", "bauhaus.nirmata.studio"), ("Dessau", "1926–2026")]
    fm, fs = fitz.Font(fontfile=BARLOW_M), fitz.Font(fontfile=BARLOW_SB)
    ls, vs = LABEL_CAP / CAP_EM, VALUE_CAP / CAP_EM
    widths = [max(MIN_CELL, fs.text_length(v, fontsize=vs) + 2 * PAD_VALUE) for _, v in cells]
    x = (W - sum(widths)) / 2
    for (label, value), w in zip(cells, widths):
        page.draw_rect(fitz.Rect(x, BOX_TOP, x + w, BOX_BOTTOM), color=WHITE, width=1.0)
        page.insert_text((x + PAD_LABEL, LABEL_BASE), label, fontsize=ls, fontname=fontname(BARLOW_M),
                         fontfile=BARLOW_M, color=WHITE)
        page.insert_text((x + PAD_VALUE, VALUE_BASE), value, fontsize=vs, fontname=fontname(BARLOW_SB),
                         fontfile=BARLOW_SB, color=WHITE)
        x += w
    return page
