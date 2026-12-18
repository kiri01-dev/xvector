# xVector decks

The xVector Labs decks, hosted on GitHub Pages: a gateway page with one card per deck.

**Live URL:** https://kiri01-dev.github.io/xvector/

**Repo:** https://github.com/kiri01-dev/xvector

The old address, `kiri01-dev.github.io/xv-sales-decks/`, is a separate repo that only forwards to this site, so links sent before the rename keep working.

## What is where

| Path | What |
|---|---|
| `index.html` | Landing page: three cards (Introduction, Technology, Vision) |
| `introduction/` | Introduction deck, a hand-kept copy of the claude.ai deck "xVector Introduction" (version 1797616430-d725, 18 Dec 2026); apply each slide edit to both |
| `vision/` | Vision deck, exported from the Slides deck "xVector vision: the agentic enterprise, built bottom-up" (version 1797616422-2066, 18 Dec 2026) |
| `technology/` | Technology deck, exported from the Slides deck "Enabling an agentic enterprise" (version 1797616413-800c, 18 Dec 2026) |
| `assets/thumbs/` | Card pictures, one per deck (960x540 WebP): the deck's cover title and drawing on the deck's colour |
| `assets/brand/` | xVector's logo from xvectorlabs.com: the wordmark in blue and in white, and the round X icon. Made by `tools/brand.py` |
| `assets/og.jpg` | The landing page's link-preview image (1200x630): the hero line and the three card pictures. Made from `tools/og.html` |
| `assets/og-introduction.jpg`, `og-technology.jpg`, `og-vision.jpg` | Each deck's link-preview image (1200x630): its cover, centred on navy |
| `archive/introduction-2026-07.html` | Forwards the old July deck link to `introduction/` (the July deck itself is in `0_DECKS/1_Sales Decks/archive/`) |
| `v2.html` | Redirects to `introduction/` |
| `tools/export_slides.py` | Turns a Slides deck's `project/` files into a standalone page |
| `tools/stamp_assets.py` | Adds a fingerprint to each image link in `index.html` and the deck pages so changed images show at once |
| `tools/og.html` | The layout of `assets/og.jpg` |
| `tools/export_decks.py` | Re-exports the Technology and Vision pages from their source folders (or a working copy), then stamps |
| `tools/refresh_images.py` | Rebuilds the card covers and all four link-preview images from the deck pages with headless Chrome, then stamps |
| `tools/make_pdfs.py` | Prints deck pages to PDF in their deck folders, moving the old PDF to `archive/` |
| `tools/check_pdf.py` | Prints a PDF's page count and sizes and draws its pages to a PNG |
| `tools/intro_edit.py` | Applies the same edits to both copies of the Introduction (claude.ai file and site page) |
| `tools/brand.py` | The logo's shapes, copied from xvectorlabs.com; every page, deck and image takes its logo and tab icon from here |
| `tools/cover_art.py` | Draws the three cover pictures, the landing-page card pictures (`card_svg()`) and the curve |
| `tools/decks.py` | Shared settings for the scripts: where each deck's page, source and PDF live |
| `_config.yml` | Tells GitHub Pages not to serve this README or `tools/` |

Links like `.../#introduction` open the gateway with that card highlighted. Each deck has a Home button that goes back to the landing page.

## Updating

Edit, then commit and push to `main`. GitHub Pages rebuilds from the root of that branch. The full routine for Claude, step by step, is in `0_DECKS/CLAUDE.md`. Run these from the repo folder:

- **Re-export Technology and Vision:** `python tools/export_decks.py` (both, from their `- source` folders) or `python tools/export_decks.py vision --src vision=<project dir>`. Both source folders refresh each time Claude publishes the deck.
  The exporter (`tools/export_slides.py`) swaps each `<x-icon>` for one of xVector's own line icons (claude.ai's icon font must not be copied onto a public site), warns about anything else it cannot draw outside claude.ai, leaves speaker notes out, renames slide ids to `slide-1`, `slide-2`… and drops CSS comments, so no working names reach the public page. A new icon name needs a drawing added to `ICONS`.
- **Edit the Introduction:** it is a hand-kept copy of its claude.ai deck. Apply each edit to both with `python tools/intro_edit.py edits.json --dc <working copy of the .dc.html> --write`.
- **A cover changed:** `python tools/refresh_images.py`. It renders each card picture from `tools/cover_art.py` to `assets/thumbs/<deck>-1.webp` (960x540), screenshots slide 1 of each deck for `assets/og-<deck>.jpg` (cover at 1120x630 on 1200x630 navy) and `tools/og.html` for `assets/og.jpg`, then stamps. Needs Chrome and Pillow. If a cover title changed, change it in `CARDS` in `tools/cover_art.py` and in the card's `alt` text in `index.html` first; the script warns when they differ.
- **PDFs:** `python tools/make_pdfs.py introduction --archive "version <old id>"`. The Technology and Vision PDFs come from the deck-sync hook when each deck is published; `make_pdfs.py` can still print them from the site pages if needed. Check a PDF with `uv run --no-project --with pypdfium2 --with pillow python tools/check_pdf.py <pdf> <out.png>`.
- **After any change in `assets/`:** run `python tools/stamp_assets.py` (the scripts above already do). It adds a fingerprint of each image to its link in `index.html` and the deck pages, so browsers fetch a changed cover at once instead of showing their saved copy for up to 10 minutes.
- **Customer-facing copy:** the landing page is shown to customers, so it names no audiences, slide counts or drafts, and the first deck is called "Introduction".

All pages carry `noindex`, so search engines skip them, but anyone with a link can open them.
