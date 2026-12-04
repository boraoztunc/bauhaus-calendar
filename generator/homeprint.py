"""A4 home-print edition: guide page + every A3 page scaled to A4 with a 5 mm border and corner trim marks."""
import pymupdf as fitz

from common import BLUE, DARK, INK, LINE, MID, NARROW_B, RED, SANS, SANS_B, YELLOW, fontname

AW, AH = 595.28, 841.89
MARGIN = 14.17                      # 5 mm white border for home printers
CW = AW - 2 * MARGIN                # trimmed width (200 mm)
CH = CW * 1190.55 / 841.89          # keeps A3 proportions
TR = fitz.Rect(MARGIN, (AH - CH) / 2, MARGIN + CW, (AH - CH) / 2 + CH)
MM = 72 / 25.4



def crop_marks(page, r):
    L, G = 9, 3   # mark length, gap from trim corner
    sh = page.new_shape()
    for x, y, sx, sy in ((r.x0, r.y0, -1, -1), (r.x1, r.y0, 1, -1), (r.x0, r.y1, -1, 1), (r.x1, r.y1, 1, 1)):
        sh.draw_line((x + sx * G, y), (x + sx * (G + L), y))
        sh.draw_line((x, y + sy * G), (x, y + sy * (G + L)))
    sh.finish(color=(0, 0, 0), width=0.3)
    sh.commit()


def build(cal_path, planner_path, year, out_path):
    cal = fitz.open(cal_path)
    plan = fitz.open(planner_path)
    out = fitz.open()
    fb, fr, fnb = (fitz.Font(fontfile=x) for x in (SANS_B, SANS, NARROW_B))
    # ---------- guide page ----------
    g = out.new_page(width=AW, height=AH)
    M = 48


    def t(pt, s, size, path, color=INK):
        g.insert_text(pt, s, fontsize=size, fontname=fontname(path), fontfile=path, color=color)


    def para(x, y, w, s, size, path, color=DARK, lead=1.45):
        f = fitz.Font(fontfile=path)
        line, yy = "", y
        for word in s.split():
            test = (line + " " + word).strip()
            if f.text_length(test, fontsize=size) > w:
                t((x, yy), line, size, path, color)
                line, yy = word, yy + size * lead
            else:
                line = test
        if line:
            t((x, yy), line, size, path, color)
        return yy + size * lead


    # label in the style of the calendar's month tags
    lab = "PRINT, TRIM & HANG"
    lw = fnb.text_length(lab, fontsize=15) + 26
    g.draw_rect(fitz.Rect(M, 56, M + lw, 84), color=None, fill=DARK, radius=0.18)
    t((M + 13, 75.5), lab, 15, NARROW_B, (1, 1, 1))
    t((M, 128), f"Your {year} Bauhaus calendar,", 24, SANS_B, INK)
    t((M, 156), "printed at home.", 24, SANS_B, INK)
    para(M, 186, AW - 2 * M, "This file holds the full calendar resized for A4. Each page has a thin white border with small "
         "corner marks. Trim along them and every page becomes borderless.", 11, SANS, MID)

    steps = [
        ("Print", RED, "circle",
         f"Print pages 2 to {cal.page_count + plan.page_count + 1} on A4 at Actual size (100%). Turn off Fit to page. Matte paper between 160 and 250 gsm feels "
         "best, if your printer takes it. Colour or black and white both work."),
        ("Trim", YELLOW, "triangle",
         "Cut along the corner marks with a ruler and craft knife. Each sheet ends up 200 × 283 mm. A guillotine trimmer "
         "makes this quick."),
        ("Stack", BLUE, "square",
         "Put the pages in order: cover, welcome message, Bauhaus intro, Gropius quote, January to December, pledge, notes, back cover. "
         "The year planner on the last page can hang on its own."),
        ("Hang", INK, "bar",
         "Clip the top edge with a binder clip, or punch one hole 10 mm from the top, centred. Hang it on a nail or with "
         "washi tape. Turn a page each month."),
    ]
    y = 268
    for i, (title, col, shape, body) in enumerate(steps, 1):
        cx, cy, s = M + 22, y + 6, 22
        if shape == "circle":
            g.draw_circle((cx, cy), s, color=None, fill=col)
        elif shape == "triangle":
            pts = [fitz.Point(cx - s, cy + s * 0.85), fitz.Point(cx, cy - s), fitz.Point(cx + s, cy + s * 0.85)]
            g.draw_polyline(pts + [pts[0]], color=None, fill=col, closePath=True)
        elif shape == "square":
            g.draw_rect(fitz.Rect(cx - s * 0.9, cy - s * 0.9, cx + s * 0.9, cy + s * 0.9), color=None, fill=col)
        else:
            g.draw_rect(fitz.Rect(cx - s, cy - s * 0.6, cx + s, cy + s * 0.6), color=None, fill=col)
        num = str(i)
        nc = INK if col == YELLOW else (1, 1, 1)
        t((cx - fb.text_length(num, fontsize=15) / 2, cy + 5.5 + (4 if shape == "triangle" else 0)), num, 15, SANS_B, nc)
        tx = M + 64
        t((tx, y), title, 15, SANS_B, INK)
        yy = para(tx, y + 20, AW - tx - M, body, 10.5, SANS, DARK)
        y = max(y + 92, yy + 26)

    # footer
    g.draw_line((M, AH - 92), (AW - M, AH - 92), color=LINE, width=0.8)
    para(M, AH - 72, AW - 2 * M, "Have an A3 printer or a print shop nearby? Use the A3 file at 100% for the full-size "
         "calendar. It has no border, so ask for borderless printing.", 9.5, SANS, MID)
    t((M, AH - 38), "1926–2026. A century of Bauhaus Dessau.", 9.5, SANS_B, DARK)

    # ---------- calendar pages + planner ----------
    for src in (cal, plan):
        for i in range(src.page_count):
            pg = out.new_page(width=AW, height=AH)
            pg.show_pdf_page(TR, src, i)
            crop_marks(pg, TR)

    out.save(out_path, garbage=4, deflate=True)
