"""Check a deck PDF: print its page count and page sizes, and draw pages to a PNG to look at.

    uv run --no-project --with pypdfium2 --with pillow python tools/check_pdf.py <pdf> <out.png>
        contact sheet of every page, three across
    uv run --no-project --with pypdfium2 --with pillow python tools/check_pdf.py <pdf> <out.png> 0 4
        pages 1 and 5 (counted from 0), stacked at 960 px wide

A deck page is 1440x810 pt (1920x1080 px).
"""

from __future__ import annotations

import sys

import pypdfium2 as pdfium
from PIL import Image


def main() -> int:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    path, out, picks = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
    pdf = pdfium.PdfDocument(path)
    sizes = sorted({tuple(round(v) for v in pdf[i].get_size()) for i in range(len(pdf))})
    print(f"{len(pdf)} pages; page sizes (pt): {sizes}")
    if picks:
        ims = [pdf[i].render(scale=960 / 1440).to_pil().convert("RGB") for i in picks]
        w, h = ims[0].size
        sheet = Image.new("RGB", (w, len(ims) * (h + 10) - 10), (200, 200, 200))
        for k, im in enumerate(ims):
            sheet.paste(im, (0, k * (h + 10)))
    else:
        ims = [pdf[i].render(scale=480 / 1440).to_pil().convert("RGB") for i in range(len(pdf))]
        cols, (w, h) = 3, ims[0].size
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (w + 10) + 10, rows * (h + 10) + 10), (200, 200, 200))
        for i, im in enumerate(ims):
            sheet.paste(im, (10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 10)))
    sheet.save(out)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
