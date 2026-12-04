"""Month grids: re-set every month page for a new year using the template's own outlined digits."""
import calendar
import datetime as dt

import pymupdf as fitz

from common import (DARK, GRAY, LINE, MONTH_PAGES, ROW6_BOTTOM, TEMPLATE_YEAR, WEEKEND, XS, YS)

ABBR = [None] + [calendar.month_abbr[m] for m in range(1, 13)]


def label_for(d, in_month):
    if d.day == 1:
        return "1 Jan" if d.month == 1 and in_month else f"{ABBR[d.month]} 1"
    return str(d.day)


def layout(year, month):
    """(row, col, date, in_month) for each visible cell, Monday first, like the original design."""
    first = dt.date(year, month, 1)
    start = first - dt.timedelta(days=first.weekday())
    ndays = calendar.monthrange(year, month)[1]
    rows = -(-(first.weekday() + ndays) // 7)
    cells = []
    for r in range(max(rows, 5)):
        for c in range(7):
            d = start + dt.timedelta(days=r * 7 + c)
            inm = d.month == month
            if r >= 5 and not inm:
                continue  # a sixth row only shows days of the month itself
            cells.append((r, c, d, inm))
    return cells


def cell_rect(r, c):
    return fitz.Rect(XS[c], YS[r], XS[c + 1], YS[r + 1] if r < 5 else ROW6_BOTTOM)


def glyph_library(template):
    """Map each label ('17', 'Mar 1', ...) to its outlined glyphs, read from the template year."""
    lib = {}
    for m, pi in zip(range(1, 13), MONTH_PAGES):
        glyphs = [g for g in template[pi].get_drawings()
                  if g["type"] == "f" and g["rect"].y0 > YS[0] + 5 and g["rect"].width < 20 and g["rect"].height < 20]
        for r, c, d, inm in layout(TEMPLATE_YEAR, m):
            cr = cell_rect(r, c)
            zone = fitz.Rect(cr.x0, cr.y0 + 5, cr.x1, cr.y0 + 45)
            unit = sorted([g for g in glyphs if zone.contains(g["rect"])], key=lambda g: g["rect"].x0)
            text = label_for(d, inm)
            if len(unit) != len(text.replace(" ", "")):
                raise RuntimeError(f"template glyphs for {text!r} not found on page {pi}")
            lib.setdefault(text, (unit, cr.x1))
    return lib


def digit_glyphs(lib):
    """Single outlined digits 0-9 in the calendar face (DIN Condensed style)."""
    digits = {str(n): lib[str(n)][0][0] for n in range(2, 10)}
    digits["1"] = lib["21"][0][1]
    digits["0"] = lib["10"][0][1]
    return digits


def _draw_unit(page, lib, text, cr, color):
    unit, src_right = lib[text]
    dx = cr.x1 - src_right
    last = max(unit, key=lambda g: g["rect"].x0)
    dy = cr.y0 + (25.0 if cr.height < 50 else 33.4) - last["rect"].y1   # one baseline for every row
    sh = page.new_shape()
    for g in unit:
        for it in g["items"]:
            if it[0] == "l":
                sh.draw_line(it[1] + (dx, dy), it[2] + (dx, dy))
            elif it[0] == "c":
                sh.draw_bezier(*(p + (dx, dy) for p in it[1:5]))
            elif it[0] == "re":
                sh.draw_rect(it[1] + (dx, dy, dx, dy))
        sh.finish(fill=color, color=None, even_odd=g.get("even_odd", False), closePath=True)
    sh.commit()


def rebuild(doc, lib, year):
    for m, pi in zip(range(1, 13), MONTH_PAGES):
        page = doc[pi]
        page.add_redact_annot(fitz.Rect(60, YS[0] - 4, 790, 1185))
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                              graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                              text=fitz.PDF_REDACT_TEXT_NONE)
        cells = layout(year, m)
        for r in range(5):
            for c in (5, 6):
                cr = cell_rect(r, c)
                page.draw_rect(fitz.Rect(cr.x0 + 0.5, cr.y0 + 0.5, cr.x1 - 0.5, cr.y1 - 0.5),
                               color=None, fill=WEEKEND, width=0)
        sh = page.new_shape()
        for y in YS:
            sh.draw_line((XS[0], y), (XS[-1], y))
        for x in XS:
            sh.draw_line((x, YS[0]), (x, YS[-1]))
        for r, c, _, _ in cells:
            if r == 5:
                cr = cell_rect(r, c)
                sh.draw_line(cr.bl, cr.br)
                sh.draw_line(cr.tl, cr.bl)
                sh.draw_line(cr.tr, cr.br)
        sh.finish(color=LINE, width=1.0, closePath=False)
        sh.commit()
        for r, c, d, inm in cells:
            _draw_unit(page, lib, label_for(d, inm), cell_rect(r, c), DARK if inm else GRAY)
