"""Rebuild the card covers and link-preview images from the deck pages, then stamp asset links.

Run it after a deck's cover (slide 1) changes, or after tools/og.html changes:
    python tools/refresh_images.py                # all three decks, then the landing image
    python tools/refresh_images.py --out <dir>    # write everything to <dir> instead, to compare first

It screenshots slide 1 of each deck page with headless Chrome at 1920x1080, and makes:
    assets/thumbs/<deck>-1.webp   card cover, 960x540 WebP
    assets/og-<deck>.jpg          link preview, the cover at 1120x630 centred on 1200x630 navy
    assets/og.jpg                 landing link preview, a screenshot of tools/og.html at 1200x630
Needs Pillow (pip install pillow).
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

from decks import DECKS, REPO, run_chrome

NAVY = (0x0A, 0x2A, 0x43)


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
            cover = shoot(REPO / d["page"], tmp / f"cover-{name}.png", 1920, 1080, "#1")
            cover.resize((960, 540), Image.LANCZOS).save(assets / "thumbs" / f"{name}-1.webp", "WEBP", quality=88, method=6)
            og = Image.new("RGB", (1200, 630), NAVY)
            og.paste(cover.resize((1120, 630), Image.LANCZOS), (40, 0))
            og.save(assets / f"og-{name}.jpg", "JPEG", quality=90)
            print(f"{name}: cover, thumb and link preview")
        # tools/og.html shows the card covers, so build it from the new thumbs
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
