"""Build every file of the Bauhaus calendar for one year.

    python generator/build.py --year 2028

Outputs go to dist/<year>/ (PDFs, social carousel) and site/assets/<year>/ (web previews).
"""
import argparse
import calendar
import json
import shutil
import tempfile
from pathlib import Path

import pymupdf as fitz

import backcover
import grid
import homeprint
import pages
import planner
import social
from common import FINAL_ORDER, ROOT, TEMPLATE

REPO = ROOT.parent


def build(year):
    dist = REPO / "dist" / str(year)
    dist.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    template = fitz.open(TEMPLATE)

    # 1. month grids from the template's own outlined digits
    lib = grid.glyph_library(template)
    doc = fitz.open(TEMPLATE)
    grid.rebuild(doc, lib, year)
    doc.save(tmp / "1-grid.pdf", garbage=4, deflate=True)

    # 2. content-stream edits: old year digits, old footnote, pledge wording
    pages.stream_edits(tmp / "1-grid.pdf", tmp / "2-stream.pdf", template, year)

    # 3. new year digits, corrected footnote, Bauhaus birthdays and milestones
    doc = fitz.open(tmp / "2-stream.pdf")
    pages.draw_years(doc, template, grid.digit_glyphs(lib), year)
    pages.draw_footnote(doc)
    pages.draw_dates(doc, year)
    doc.select(FINAL_ORDER)
    backcover.add(doc, year)
    a3 = dist / f"Bauhaus-Calendar-{year}-A3.pdf"
    doc.save(a3, garbage=4, deflate=True)

    # 4. year planner (A3 + A4)
    p3 = dist / f"Bauhaus-Year-Planner-{year}-A3.pdf"
    planner.build(year, p3)
    p4 = dist / f"Bauhaus-Year-Planner-{year}-A4.pdf"
    src, out = fitz.open(p3), fitz.open()
    pg = out.new_page(width=595.28, height=841.89)
    pg.show_pdf_page(pg.rect, src, 0)
    out.save(p4, garbage=4, deflate=True)

    # 5. A4 home-print edition
    homeprint.build(a3, p3, year, dist / f"Bauhaus-Calendar-{year}-A4-Home-Print.pdf")

    # 6. social carousel + site previews
    social.carousel(a3, dist / "social", year)
    social.web_previews(a3, p3, REPO / "site" / "assets" / str(year))
    shutil.copy(ROOT / "data" / "bauhaus-dates.json", REPO / "site" / "data" / "bauhaus-dates.json")
    shutil.rmtree(tmp)

    files = sorted(p.name for p in dist.glob("*.pdf"))
    print(json.dumps({"year": year, "files": files}, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, required=True)
    build(ap.parse_args().year)
