"""Edits outside the month grids: cover year, closing-page year, template corrections, Bauhaus dates."""
import pikepdf
import pymupdf as fitz
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from common import (CLOSING, COVER, GRAY, GROPIUS, MID, MONTH_PAGES, NARROW, NARROW_B, PLEDGE, RED, SANS, SANS_B,
                    TEMPLATE_YEAR, WHITE, XS, YS, cell_of, fontname, load_dates)
from pdfops import all_paths, close, draw_drawing, remove_paths


# ---------------------------------------------------------------- locating template glyphs
def cover_year_glyphs(template):
    gs = [g for g in template[COVER].get_drawings()
          if g["type"] == "f" and 375 < g["rect"].x0 < 420 and 1095 < g["rect"].y0 < 1102 and g["rect"].height > 10]
    gs.sort(key=lambda g: g["rect"].x0)
    assert len(gs) == 4, f"cover year glyphs: {len(gs)}"
    return gs


def closing_year_glyphs(template):
    gs = [g for g in template[CLOSING].get_drawings()
          if g["type"] == "f" and 90 < g["rect"].x0 < 150 and 940 < g["rect"].y0 < 949 and g["rect"].height > 10]
    gs.sort(key=lambda g: g["rect"].x0)
    assert len(gs) == 4, f"closing year glyphs: {len(gs)}"
    return gs


# ---------------------------------------------------------------- stream edits (pikepdf)
def stream_edits(pdf_in, pdf_out, template, year):
    """Remove old year glyphs + old footnote, and insert 'of' in the pledge. Pure content-stream surgery."""
    pdf = pikepdf.open(pdf_in)
    old, new = str(TEMPLATE_YEAR), str(year)
    cover = cover_year_glyphs(template)
    remove_paths(pdf, COVER, [g["rect"] for g, a, b in zip(cover, old, new) if a != b])
    remove_paths(pdf, CLOSING, [g["rect"] for g in closing_year_glyphs(template)])
    _remove_gropius_footnote(pdf)
    _pledge_insert_of(pdf)
    pdf.save(pdf_out)


def _remove_gropius_footnote(pdf):
    page = pdf.pages[GROPIUS]
    ops = list(pikepdf.parse_content_stream(page))
    drop = set()
    for st, en, r, op, _ in all_paths(ops):
        if r.y0 > 1030 and op in ("f", "f*"):
            drop.update(range(st, en + 1))
    page.Contents = pdf.make_stream(pikepdf.unparse_content_stream([o for k, o in enumerate(ops) if k not in drop]))


def _pledge_insert_of(pdf):
    """'to create without fear judgement.' -> 'to create without fear of judgement.' using the page's own glyphs."""
    page = pdf.pages[PLEDGE]
    ops = list(pikepdf.parse_content_stream(page))
    paths = [p for p in all_paths(ops) if p[3] in ("f", "f*") and p[2].width > 1.5 and p[2].x0 > 100]
    line1 = [p for p in paths if 160 < p[2].y0 < 185]
    line4 = [p for p in paths if 280 < p[2].y0 < 305]
    judg = [p for p in line1 if p[2].x0 > 283]
    of = sorted([p for p in line4 if 180 < p[2].x0 < 196], key=lambda p: p[2].x0)
    assert len(judg) == 10 and len(of) == 2, (len(judg), len(of))
    to1, to4 = min(line1, key=lambda p: p[2].x0), min(line4, key=lambda p: p[2].x0)
    fear_end = max(p[2].x1 for p in line1 if p[2].x0 < 283)
    dy = -(to1[2].y1 - to4[2].y1)                     # PDF space is bottom-up
    dx_of = fear_end + 5.6 - of[0][2].x0
    shift = (of[1][2].x1 + dx_of + 3.9) - min(p[2].x0 for p in judg)

    Op, I = pikepdf.Operator, pikepdf.ContentStreamInstruction
    new_ops = list(ops)
    inserts = []  # (index, [ops]) applied back to front
    for st, en, r, op, ctm in judg:
        inserts.append((en + 1, [I([], Op("Q"))]))
        inserts.append((st, [I([], Op("q")), I([1, 0, 0, 1, shift, 0], Op("cm"))]))
    for st, en, r, op, ctm in of:   # copy "of" from line 4, in place, translated up to line 1
        inserts.append((en + 1, [I([], Op("q")), I([1, 0, 0, 1, dx_of, dy], Op("cm"))]
                        + list(ops[st:en + 1]) + [I([], Op("Q"))]))
    for idx, seq in sorted(inserts, key=lambda t: t[0], reverse=True):
        new_ops[idx:idx] = seq
    page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new_ops))


# ---------------------------------------------------------------- drawing (pymupdf)
def _digit_height_em(path, ch="2"):
    f = TTFont(path)
    gs = f.getGlyphSet()
    pen = BoundsPen(gs)
    gs[f.getBestCmap()[ord(ch)]].draw(pen)
    return pen.bounds[3] / f["head"].unitsPerEm


def draw_years(doc, template, digits, year):
    old, new = str(TEMPLATE_YEAR), str(year)
    cover = cover_year_glyphs(template)
    s = cover[0]["rect"].height / digits["2"]["rect"].height
    base = cover[0]["rect"].y1
    for g, a, b in zip(cover, old, new):
        if a != b:
            src = digits[b]
            x0 = g["rect"].x0
            draw_drawing(doc[COVER], src,
                         lambda p, r=src["rect"], x0=x0: fitz.Point(x0 + (p.x - r.x0) * s, base + (p.y - r.y1) * s),
                         WHITE)
    close = closing_year_glyphs(template)
    h = close[0]["rect"].height
    size = h / _digit_height_em(SANS_B)
    doc[CLOSING].insert_text((close[0]["rect"].x0 - 0.4, close[0]["rect"].y1), new, fontsize=size,
                             fontname=fontname(SANS_B), fontfile=SANS_B, color=WHITE)


def draw_footnote(doc):
    page = doc[GROPIUS]
    font = fitz.Font(fontfile=SANS)
    size, sx, bw = 15.9, 0.988, 0.022
    lines = ["Walter Gropius was a German-American architect who founded the Bauhaus School",
             "in 1919. With Alvar Aalto, Ludwig Mies van der Rohe, Le Corbusier",
             "and Frank Lloyd Wright, he is a pioneer of modern architecture."]
    for i, (t, y) in enumerate(zip(lines, (1057.6, 1079.6, 1101.6))):
        w = font.text_length(t, fontsize=size) * sx
        pt = fitz.Point(421.0 - w / 2, y)
        page.insert_text(pt, t, fontsize=size, fontname=fontname(SANS), fontfile=SANS, color=WHITE, fill=WHITE,
                         render_mode=2, border_width=bw, morph=(pt, fitz.Matrix(sx, 1)))
        if i == 0:
            ss = size * 0.85
            sp = fitz.Point(pt.x - font.text_length("*", fontsize=ss) - 0.3, y - 4.6)
            page.insert_text(sp, "*", fontsize=ss, fontname=fontname(SANS), fontfile=SANS, color=WHITE, fill=WHITE,
                             render_mode=2, border_width=bw)


def draw_dates(doc, year):
    fb = fitz.Font(fontfile=NARROW_B)
    for (m, d), e in load_dates().items():
        page = doc[MONTH_PAGES[m - 1]]
        r, c = cell_of(year, m, d)
        x0, x1 = XS[c], XS[c + 1]
        y1 = YS[r + 1] if r < 5 else YS[5] + 36
        x = xn = x0 + 9
        if e["kind"] == "milestone":
            page.draw_rect(fitz.Rect(x, y1 - 27.2, x + 5, y1 - 22.2), color=None, fill=RED)
            xn = x + 8
        size = 8.6
        while fb.text_length(e["name"], fontsize=size) > (x1 - 8) - xn and size > 6.5:
            size -= 0.2
        page.insert_text((xn, y1 - 22.0), e["name"], fontsize=size, fontname=fontname(NARROW_B), fontfile=NARROW_B,
                         color=MID)
        page.insert_text((x, y1 - 11.5), e["sub"], fontsize=7.8, fontname=fontname(NARROW), fontfile=NARROW,
                         color=GRAY)
