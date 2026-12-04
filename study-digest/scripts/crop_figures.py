"""Crop figures and tables out of a PDF into PNG files.

Run with PyMuPDF through uv, so nothing has to be installed:

    uv run --with pymupdf python crop_figures.py <pdf> <spec.json> <out_dir>

spec.json is a list of items:

    [
      {"id": "fig1", "label": "Figure 1", "page": 3},
      {"id": "tab2", "label": "Table 2", "page": 7},
      {"id": "slide12", "page": 12, "whole_page": true},
      {"id": "fig4", "page": 9, "clip": [50, 80, 560, 400]}
    ]

- `page` is the 1-based PDF page.
- `label` is the caption prefix as printed ("Figure 3", "Fig. 3", "Table 2").
  The script finds that caption on the page and takes the graphics above a
  figure caption, or below a table caption, up to the nearest body text.
- `whole_page` renders the full page (slides, or when cropping fails).
- `clip` is an explicit rectangle in PDF points [x0, y0, x1, y1], origin top
  left; use it to correct a crop after looking at it.

Writes <out_dir>/<id>.png for each item and prints a JSON report with the
rectangle used, the page size and the method ("caption", "clip",
"whole_page" or "fallback_page" when the caption was not found). Look at
every PNG: the heuristic is good on typical papers, not perfect.
"""

import json
import os
import re
import sys

import pymupdf as fitz

DPI = 200
PAD = 6  # points of margin around a crop


def is_body_text(block, page_width, boxes=()):
    """A paragraph of running text, as opposed to a label inside a figure.

    Text inside a drawn box (an example prompt, a listing) belongs to a figure.
    """
    x0, y0, x1, y1, text = block[:5]
    r = fitz.Rect(x0, y0, x1, y1)
    if any(b.contains(r) for b in boxes):
        return False
    words = len(text.split())
    wide = (x1 - x0) > 0.3 * page_width
    return words >= 25 and wide or words >= 60


def drawn_boxes(page):
    """Rectangles drawn around content: frames of examples, listings, panels."""
    out = []
    for d in page.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.width > 50 and r.height > 20 and r.width < page.rect.width * 0.99:
            out.append(fitz.Rect(r.x0 - 2, r.y0 - 2, r.x1 + 2, r.y1 + 2))
    return out


def caption_regex(label):
    # "Figure 3" also matches "Fig. 3", "FIGURE 3", "Figure 3:" but not "Figure 31".
    m = re.match(r"\s*(fig(?:ure)?\.?|table)\s*([A-Za-z]?\d+)", label, re.I)
    if not m:
        return None
    kind, num = m.group(1).lower(), re.escape(m.group(2))
    prefix = r"(fig(?:ure)?\.?)" if kind.startswith("fig") else r"(table)"
    # A caption has punctuation after the number ("Figure 3:", "Table 2.");
    # a reference in body text usually does not ("Table 2 shows ...").
    strict = re.compile(r"^\s*" + prefix + r"\s*" + num + r"\s*[:.|]", re.I)
    loose = re.compile(r"^\s*" + prefix + r"\s*" + num + r"(?![0-9])", re.I)
    return strict, loose


ANY_CAPTION = re.compile(r"^\s*(fig(?:ure)?\.?|table)\s*[A-Za-z]?\d+\s*[:.|]", re.I)


def text_blocks(page):
    """Text blocks as (x0, y0, x1, y1, text, 0, 0), split where a line starts
    a caption: PyMuPDF sometimes merges a caption with the sub-figure labels
    above it into one block."""
    out = []
    for b in page.get_text("dict")["blocks"]:
        if b.get("type") != 0:
            continue
        groups, cur = [], []
        for line in b["lines"]:
            text = "".join(sp["text"] for sp in line["spans"])
            if cur and ANY_CAPTION.match(text):
                groups.append(cur)
                cur = []
            cur.append((fitz.Rect(line["bbox"]), text))
        if cur:
            groups.append(cur)
        for g in groups:
            r = fitz.Rect(g[0][0])
            for lr, _ in g[1:]:
                r |= lr
            out.append((r.x0, r.y0, r.x1, r.y1, "\n".join(t for _, t in g), 0, 0))
    return out


def find_caption(page, label):
    rxs = caption_regex(label)
    if rxs is None:
        return None
    blocks = text_blocks(page)
    for rx in rxs:
        for b in blocks:
            if rx.match(b[4]):
                return b
    return None


def graphics_rects(page):
    rects = [fitz.Rect(i["bbox"]) for i in page.get_image_info()]
    for d in page.get_drawings():
        r = d["rect"]
        if r.width > 2 or r.height > 2:  # skip hairline dots
            rects.append(fitz.Rect(r))
    return [r for r in rects if not r.is_empty and r.width < page.rect.width * 0.99]


def overlaps_x(a, b):
    return min(a.x1, b.x1) - max(a.x0, b.x0) > 0


def nearest_table(page, cap):
    """The detected table closest to the caption, preferring one below it."""
    try:
        tables = [fitz.Rect(t.bbox) for t in page.find_tables().tables]
    except Exception:
        return None
    tables = [t for t in tables if overlaps_x(t, cap)]
    # A table's box may overlap its caption slightly, and must be close to it:
    # a far-away table is another table's.
    below = [t for t in tables if t.y0 >= cap.y0 and t.y0 - cap.y1 < 40]
    above = [t for t in tables if t.y1 <= cap.y1 and cap.y0 - t.y1 < 40]
    if below:
        return min(below, key=lambda t: t.y0)
    if above:
        return max(above, key=lambda t: t.y1)
    return None


def crop_by_caption(page, caption, is_table):
    W = page.rect.width
    cap = fitz.Rect(caption[:4])
    if is_table:
        t = nearest_table(page, cap)
        if t is not None:
            region = t | cap
            region = fitz.Rect(region.x0 - PAD, region.y0 - PAD, region.x1 + PAD, region.y1 + PAD)
            return region & page.rect, True
    blocks = text_blocks(page)
    # Column of the figure: the caption's horizontal extent, widened to the
    # full text width when the caption spans most of the page.
    col = fitz.Rect(cap.x0, 0, cap.x1, page.rect.height)
    if cap.width > 0.55 * W:
        col.x0, col.x1 = 0, W

    boxes = drawn_boxes(page)
    body = [fitz.Rect(b[:4]) for b in blocks
            if is_body_text(b, W, boxes) and fitz.Rect(b[:4]) != cap]
    body = [r for r in body if overlaps_x(r, col)]

    if not is_table:
        # Region above the caption, below the nearest body text above it.
        top = max([r.y1 for r in body if r.y1 <= cap.y0 + 1] + [page.rect.y0 + 20])
        region = fitz.Rect(col.x0, top, col.x1, cap.y0)
    else:
        # Region below the caption, above the nearest body text below it.
        bottom = min([r.y0 for r in body if r.y0 >= cap.y1 - 1] + [page.rect.y1 - 20])
        region = fitz.Rect(col.x0, cap.y1, col.x1, bottom)

    # Tighten to the graphics and short text inside the region.
    parts = [r for r in graphics_rects(page) if r.intersects(region)]
    parts += [fitz.Rect(b[:4]) for b in blocks
              if fitz.Rect(b[:4]).intersects(region) and not is_body_text(b, W, boxes)
              and fitz.Rect(b[:4]) != cap]
    parts = [r & region for r in parts]
    parts = [r for r in parts if not r.is_empty]
    if parts:
        tight = fitz.Rect(parts[0])
        for r in parts[1:]:
            tight |= r
        region = tight

    # Include the caption itself.
    region |= cap
    region = fitz.Rect(region.x0 - PAD, region.y0 - PAD, region.x1 + PAD, region.y1 + PAD)
    return region & page.rect, bool(parts)


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    pdf_path, spec_path, out_dir = sys.argv[1:]
    with open(spec_path) as f:
        spec = json.load(f)
    doc = fitz.open(pdf_path)
    os.makedirs(out_dir, exist_ok=True)

    report = []
    for item in spec:
        entry = {"id": item["id"], "page": item["page"]}
        try:
            page = doc[item["page"] - 1]
            entry["page_size"] = [round(page.rect.width), round(page.rect.height)]
            if item.get("whole_page"):
                clip, method = page.rect, "whole_page"
            elif item.get("clip"):
                clip, method = fitz.Rect(item["clip"]) & page.rect, "clip"
            else:
                label = item.get("label", "")
                caption = find_caption(page, label)
                if caption is None:
                    clip, method = page.rect, "fallback_page"
                    entry["note"] = f"caption '{label}' not found on page {item['page']}"
                else:
                    is_table = label.strip().lower().startswith("tab")
                    clip, found = crop_by_caption(page, caption, is_table)
                    method = "caption"
                    if not found:
                        entry["note"] = "no graphics found next to the caption; check the crop"
            pix = page.get_pixmap(dpi=DPI, clip=clip, annots=False)  # no reader highlights
            out = os.path.join(out_dir, f"{item['id']}.png")
            pix.save(out)
            entry.update(method=method, file=out,
                         clip=[round(v) for v in (clip.x0, clip.y0, clip.x1, clip.y1)])
        except Exception as e:  # report and continue with the other items
            entry.update(method="error", note=str(e))
        report.append(entry)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
