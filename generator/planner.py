"""One-page year planner in Bauhaus primary colours (A3 portrait)."""
import calendar

import pymupdf as fitz

from common import BLUE, GRAY, INK, LINE, MID, NARROW, NARROW_B, RED, SANS, SANS_B, YELLOW, fontname

W, H = 841.89, 1190.55


def build(year, out):
  doc = fitz.open()
  p = doc.new_page(width=W, height=H)
  fb, fr, fnb, fn = (fitz.Font(fontfile=x) for x in (SANS_B, SANS, NARROW_B, NARROW))


  def text(pt, s, size, font, path, color=INK, name=None):
      p.insert_text(pt, s, fontsize=size, fontname=name or fontname(path), fontfile=path, color=color)


  def rtext(xr, y, s, size, font, path, color=INK):
      text((xr - font.text_length(s, fontsize=size), y), s, size, font, path, color)


  def ctext(xc, y, s, size, font, path, color=INK):
      text((xc - font.text_length(s, fontsize=size) / 2, y), s, size, font, path, color)


  M = 48
  # ---------- header ----------
  text((M - 4, 150), str(year), 128, fb, SANS_B, INK)
  text((M, 186), "YEAR PLANNER", 22, fb, SANS_B, INK)

  # Bauhaus composition, top right
  cx = W - M
  p.draw_rect(fitz.Rect(cx - 150, 58, cx - 60, 148), color=None, fill=BLUE)
  p.draw_circle((cx - 52, 150), 52, color=None, fill=RED)
  tri = [fitz.Point(cx - 175, 205), fitz.Point(cx - 120, 110), fitz.Point(cx - 65, 205)]
  p.draw_polyline(tri + [tri[0]], color=None, fill=YELLOW, closePath=True)
  p.draw_line((cx - 190, 212), (cx, 212), color=INK, width=3)

  # ---------- grid ----------
  top = 240
  hdr_h = 30
  left = M + 22          # room for day-number gutter
  gw = W - M - left
  cw = gw / 12
  rh = (H - 82 - (top + hdr_h)) / 31
  cols = [RED, YELLOW, BLUE, INK]
  for m in range(1, 13):
      x0 = left + (m - 1) * cw
      fill = cols[(m - 1) % 4]
      p.draw_rect(fitz.Rect(x0 + 1, top, x0 + cw - 1, top + hdr_h), color=None, fill=fill)
      tc = INK if fill == YELLOW else (1, 1, 1)
      ctext(x0 + cw / 2, top + 19.5, calendar.month_abbr[m].upper(), 12, fnb, NARROW_B, tc)

  for d in range(1, 32):
      y0 = top + hdr_h + (d - 1) * rh
      rtext(left - 6, y0 + rh / 2 + 3.6, str(d), 9.5, fnb, NARROW_B, MID)
      for m in range(1, 13):
          x0 = left + (m - 1) * cw
          r = fitz.Rect(x0 + 1, y0 + 1, x0 + cw - 1, y0 + rh - 1)
          if d > calendar.monthrange(year, m)[1]:
              p.draw_rect(r, color=None, fill=(0.93, 0.93, 0.93))
              continue
          wd = calendar.weekday(year, m, d)
          p.draw_rect(r, color=LINE, fill=(0.955, 0.955, 0.955) if wd >= 5 else None, width=0.6)
          text((r.x0 + 3, r.y0 + 9.2), "MTWTFSS"[wd], 7, fn, NARROW, GRAY if wd < 5 else MID)
  # ---------- footer ----------
  fy = H - 52
  text((left + 1, fy), "Bauhaus edition  ·  1926–2026, a century of Bauhaus Dessau", 9, fr, SANS, GRAY)
  rtext(W - M - 1, fy, f"{year} Bauhaus calendar by Nirmata Studio", 9, fr, SANS, GRAY)

  doc.save(out, garbage=4, deflate=True)
