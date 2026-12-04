"""Low-level helpers: find, remove, move and redraw outlined glyph paths."""
import pikepdf
import pymupdf as fitz

H = 1190.55  # A3 page height, for converting PDF (bottom-up) to top-down coordinates


def _mul(m, n):
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + b * C, a * B + b * D, c * A + d * C, c * B + d * D, e * A + f * C + E, e * B + f * D + F)


def all_paths(ops):
    """Every painted path: (start_op, paint_op, bbox in top-down coords, paint operator, ctm)."""
    ctm, stack, out, start, pts = (1, 0, 0, 1, 0, 0), [], [], None, []
    for k, o in enumerate(ops):
        op = str(o.operator)
        if op == "q":
            stack.append(ctm)
        elif op == "Q":
            ctm = stack.pop()
        elif op == "cm":
            ctm = _mul(tuple(float(x) for x in o.operands), ctm)
        elif op in ("m", "l", "c", "v", "y", "re", "h"):
            if start is None:
                start = k
            v = [float(x) for x in o.operands]
            raw = [(v[0], v[1]), (v[0] + v[2], v[1] + v[3])] if op == "re" else list(zip(v[0::2], v[1::2]))
            a, b, c, d, e, f = ctm
            pts += [(a * x + c * y + e, b * x + d * y + f) for x, y in raw]
            continue
        elif op in ("f", "f*", "S", "s", "B", "B*", "b", "b*", "n") and start is not None and pts:
            xs = [p[0] for p in pts]
            ys = [H - p[1] for p in pts]
            out.append((start, k, fitz.Rect(min(xs), min(ys), max(xs), max(ys)), op, ctm))
        start, pts = None, []
    return out


def close(a, b, tol=0.6):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def remove_paths(pdf, page_index, rects):
    """Delete the filled paths whose bbox matches one of `rects` (no redaction side effects)."""
    page = pdf.pages[page_index]
    ops = list(pikepdf.parse_content_stream(page))
    drop = set()
    for st, en, r, op, _ in all_paths(ops):
        if op in ("f", "f*") and any(close(r, t) for t in rects):
            drop.update(range(st, en + 1))
    page.Contents = pdf.make_stream(pikepdf.unparse_content_stream([o for k, o in enumerate(ops) if k not in drop]))
    return len(drop)


def draw_drawing(page, g, transform, fill):
    """Redraw a pymupdf drawing (glyph) through a point transform."""
    sh = page.new_shape()
    for it in g["items"]:
        if it[0] == "l":
            sh.draw_line(transform(it[1]), transform(it[2]))
        elif it[0] == "c":
            sh.draw_bezier(*(transform(p) for p in it[1:5]))
        elif it[0] == "re":
            r = it[1]
            sh.draw_polyline([transform(p) for p in (r.tl, r.tr, r.br, r.bl, r.tl)])
    sh.finish(fill=fill, color=None, even_odd=g.get("even_odd", False), closePath=True)
    sh.commit()


def shift(dx, dy):
    return lambda p: fitz.Point(p.x + dx, p.y + dy)


def fit(src_rect, ref_h, x0, y1, h):
    """Scale so `ref_h` maps to `h`, then align left/bottom to (x0, y1)."""
    s = h / ref_h
    return lambda p: fitz.Point(x0 + (p.x - src_rect.x0) * s, y1 + (p.y - src_rect.y1) * s)
