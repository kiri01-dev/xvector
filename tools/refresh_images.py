"""Rebuild the landing-page card pictures and the link-preview images, then stamp asset links.

Run it after a deck's cover (slide 1) changes, after the card drawings in tools/cover_art.py
change, or after tools/og.html changes:
    python tools/refresh_images.py                # all three decks, then the landing image
    python tools/refresh_images.py --out <dir>    # write everything to <dir> instead, to compare first

It renders with headless Chrome at 1920x1080, and makes:
    assets/thumbs/<deck>-1.webp   card picture, 960x540 WebP: the deck's cover title and picture on
                                  the deck's colour, drawn by card_svg() in tools/cover_art.py
    assets/og-<deck>.jpg          link preview, slide 1 of the deck page at 1120x630 centred on 1200x630 navy
    assets/og.jpg                 landing link preview, a screenshot of tools/og.html at 1200x630
Needs Pillow (pip install pillow). It warns when a card title no longer matches the deck's cover.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

from cover_art import CARDS, card_svg
from decks import DECKS, REPO, run_chrome

NAVY = (0x0A, 0x2A, 0x43)
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400..700&display=swap">'


def card_page(name: str, tmp: Path) -> Path:
    page = tmp / f"card-{name}.html"
    page.write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONT}<style>body{{margin:0}}svg{{display:block}}'
                    f'</style></head><body>{card_svg(name)}</body></html>', encoding="utf-8")
    return page


def check_title(name: str, page: Path) -> None:
    """Warn if the card's title is no longer the deck's cover title."""
    title = " ".join(CARDS[name]["title"])
    html = page.read_text(encoding="utf-8").replace("<br>", " ")
    if title not in re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)):
        print(f"WARNING {name}: the card says \"{title}\" but the deck page has no such title; update CARDS in tools/cover_art.py")


def shoot(page: Path, out: Path, w: int, h: int, hash_: str = "") -> Image.Image:
    run_chrome(page.as_uri() + hash_, f"--window-size={w},{h}", f"--screenshot={out}")
    im = Image.open(out).convert("RGB")
    if im.size != (w, h):
        raise SystemExit(f"{page.name}: screenshot is {im.size}, expected {(w, h)}")
    return im


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, help="write images here instead of assets/ (no stamping)")
    ap.add_argument("--keep", type=Path, help="also keep the full-size screenshots in this folder")
    args = ap.parse_args()
    assets = args.out or REPO / "assets"
    (assets / "thumbs").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name, d in DECKS.items():
            check_title(name, REPO / d["page"])
            card = shoot(card_page(name, tmp), tmp / f"card-{name}.png", 1920, 1080)
            card.resize((960, 540), Image.LANCZOS).save(assets / "thumbs" / f"{name}-1.webp", "WEBP", quality=88, method=6)
            cover = shoot(REPO / d["page"], tmp / f"cover-{name}.png", 1920, 1080, "#1")
            og = Image.new("RGB", (1200, 630), NAVY)
            og.paste(cover.resize((1120, 630), Image.LANCZOS), (40, 0))
            og.save(assets / f"og-{name}.jpg", "JPEG", quality=90)
            print(f"{name}: card picture and link preview")
        # tools/og.html shows the card pictures, so build it from the new thumbs
        page = REPO / "tools/og.html"
        if args.out:
            page = tmp / "og-page" / "tools" / "og.html"
            page.parent.mkdir(parents=True)
            shutil.copyfile(REPO / "tools/og.html", page)
            shutil.copytree(assets / "thumbs", page.parent.parent / "assets" / "thumbs")
        shoot(page, tmp / "og.png", 1200, 630).save(assets / "og.jpg", "JPEG", quality=90)
        print("landing: og.jpg")
        if args.keep:
            args.keep.mkdir(parents=True, exist_ok=True)
            for f in tmp.glob("*.png"):
                shutil.copyfile(f, args.keep / f.name)
    if not args.out:
        subprocess.run([sys.executable, str(REPO / "tools/stamp_assets.py")], cwd=REPO, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
