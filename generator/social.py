"""Instagram carousel (1080 x 1350) and web previews rendered from the finished A3 PDF."""
from pathlib import Path

import pymupdf as fitz
from PIL import Image

from common import CLOSING, COVER, FINAL_ORDER, GROPIUS, INTRO, MONTH_PAGES, NOTES_PAGE, PLEDGE, final

PAPER = (236, 234, 229)


def _render(page, dpi):
    pix = page.get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _crop45(im, bottom_offset=0.0):
    w, h = im.size
    ch = int(w * 1.25)
    off = int(h * bottom_offset)
    return im.crop((0, h - ch - off, w, h - off))


def _on_paper(im, W=1080, H=1350):
    canvas = Image.new("RGB", (W, H), PAPER)
    ph = 1190
    pw = int(ph / 1.4142)
    im = im.resize((pw, ph), Image.LANCZOS)
    canvas.paste(Image.new("RGB", (pw, ph), (205, 202, 196)), ((W - pw) // 2 + 8, (H - ph) // 2 + 10))
    canvas.paste(im, ((W - pw) // 2, (H - ph) // 2))
    return canvas


def carousel(pdf_path, out_dir, year, months=(12, 1, 8)):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf_path)
    _crop45(_render(doc[final(COVER)], 220)).resize((1080, 1350), Image.LANCZOS).save(out / "01-cover.png")
    for n, m in enumerate(months, 2):
        _on_paper(_render(doc[final(MONTH_PAGES[m - 1])], 220)).save(out / f"0{n}-month-{m:02d}.png")
    _crop45(_render(doc[final(CLOSING)], 220), 0.015).resize((1080, 1350), Image.LANCZOS).save(out / "05-closing.png")
    (out / "caption.txt").write_text(
        f"100 years ago, the Bauhaus building in Dessau opened its doors.\n\n"
        f"My Bauhaus calendar for {year} is out: twelve months of archive photographs from the school, "
        f"the birthdays of Bauhaus masters and students marked through the year, a creativity pledge, "
        f"notes pages and a free year planner.\n\n"
        f"Free to download. Print on A3, or on A4 at home with the trim guide included.\n\n"
        f"bauhaus.nirmata.studio\n\n"
        f"#bauhaus #bauhausdessau #design #calendar{year} #typography\n")


def web_previews(pdf_path, planner_path, out_dir, width=1000):
    """WebP previews for the site: cover, intro pages, 12 months, pledge, closing, planner."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf_path)
    names = {COVER: "cover", INTRO: "intro", GROPIUS: "gropius", PLEDGE: "pledge", NOTES_PAGE: "notes",
             CLOSING: "closing", **{p: f"month-{m:02d}" for m, p in enumerate(MONTH_PAGES, 1)}}
    for tpl, name in names.items():
        im = _render(doc[final(tpl)], 150)
        im = im.resize((width, int(width * im.height / im.width)), Image.LANCZOS)
        im.save(out / f"{name}.webp", "WEBP", quality=82, method=6)
    im = _render(doc[doc.page_count - 1], 150)
    im.resize((width, int(width * im.height / im.width)), Image.LANCZOS).save(out / "back.webp", "WEBP",
                                                                              quality=82, method=6)
    im = _render(fitz.open(planner_path)[0], 150)
    im.resize((width, int(width * im.height / im.width)), Image.LANCZOS).save(out / "planner.webp", "WEBP",
                                                                              quality=85, method=6)
