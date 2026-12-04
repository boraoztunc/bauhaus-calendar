"""Shared constants for the Bauhaus calendar generator."""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
SANS = str(FONTS / "NimbusSans-Regular.ttf")
SANS_B = str(FONTS / "NimbusSans-Bold.ttf")
NARROW = str(FONTS / "NimbusSansNarrow-Regular.ttf")
NARROW_B = str(FONTS / "NimbusSansNarrow-Bold.ttf")
TEMPLATE = ROOT / "template" / "Bauhaus-Print-2025.pdf"
TEMPLATE_YEAR = 2025

# Page indexes in the 18-page A3 template
COVER, INTRO, GROPIUS = 0, 1, 2
MONTH_PAGES = list(range(3, 15))          # January .. December
PLEDGE, NOTES_PAGE, CLOSING = 15, 16, 17

# Order of pages in the finished calendar: the closing message opens the year, notes end it
FINAL_ORDER = [COVER, CLOSING, INTRO, GROPIUS, *MONTH_PAGES, PLEDGE, NOTES_PAGE]


def final(template_index):
    """Position of a template page in the finished calendar."""
    return FINAL_ORDER.index(template_index)

A3 = (841.89, 1190.55)
A4 = (595.28, 841.89)

# Month grid geometry (points, top-left origin)
XS = [77.3, 175.7, 273.8, 371.9, 470.0, 568.1, 666.2, 764.6]
YS = [627.3, 727.3, 827.2, 927.2, 1027.1, 1127.1]
ROW6_BOTTOM = 1163.0


def rgb(*v):
    return tuple(x / 255 for x in v)


DARK = rgb(52, 67, 77)
GRAY = rgb(154, 161, 166)
MID = rgb(112, 122, 130)
LINE = rgb(215, 218, 220)
WEEKEND = rgb(249, 249, 249)
RED = (0.86, 0.17, 0.13)
YELLOW = (0.98, 0.77, 0.09)
BLUE = (0.09, 0.31, 0.64)
INK = (0.10, 0.10, 0.10)
WHITE = (1, 1, 1)


def load_dates():
    """Bauhaus birthdays and milestones, keyed by (month, day)."""
    raw = json.loads((ROOT / "data" / "bauhaus-dates.json").read_text())
    return {(e["month"], e["day"]): e for e in raw}


def cell_of(year, month, day):
    first = dt.date(year, month, 1)
    idx = first.weekday() + day - 1
    return idx // 7, idx % 7


def fontname(path):
    return Path(path).stem.replace("-", "")
