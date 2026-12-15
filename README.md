# xVector decks

The xVector Labs decks, hosted on GitHub Pages: a gateway page with one card per deck.

**Live URL:** https://kiri01-dev.github.io/xvector/

**Repo:** https://github.com/kiri01-dev/xvector

The old address, `kiri01-dev.github.io/xv-sales-decks/`, is a separate repo that only forwards to this site, so links sent before the rename keep working.

## What is where

| Path | What |
|---|---|
| `index.html` | Landing page: three cards (Introduction, Technology, Vision) |
| `introduction/` | Introduction deck, a hand-kept copy of the claude.ai Introduction deck's slides (apply each slide edit to both) |
| `vision/` | Vision deck, exported from the Slides deck "xVector vision: the agentic enterprise, built bottom-up" |
| `technology/` | Technology deck, exported from the Slides deck "Enabling an agentic enterprise" (version 1797347778-ab07, 15 Dec 2026) |
| `assets/thumbs/` | Card covers, one per deck (960x540 WebP) |
| `assets/og.jpg` | Link-preview image (1200x630) |
| `archive/introduction-2026-07.html` | The July version of the introduction deck |
| `v2.html` | Redirects to `introduction/` |
| `tools/export_slides.py` | Turns a Slides deck's `project/` files into a standalone page |
| `tools/stamp_assets.py` | Adds a fingerprint to each image link in `index.html` so changed images show at once |
| `_config.yml` | Tells GitHub Pages not to serve this README or `tools/` |

Links like `.../#introduction` open the gateway with that card highlighted. Each deck has a Home button that goes back to the landing page.

## Updating

Edit, then commit and push to `main`. GitHub Pages rebuilds from the root of that branch.

- **Re-export a Slides deck:** save the deck's `project/deck.json`, `project/deck.css` and `project/slides/*.html`, then run
  `python tools/export_slides.py <path-to-project> vision/index.html --title "xVector Labs – Vision"`.
  It swaps each `<x-icon>` for one of xVector's own line icons (claude.ai's icon font must not be copied onto a public site), warns about anything else it cannot draw outside claude.ai (uploaded pictures, `<x-shape>` and other Slides-only shapes) and leaves speaker notes out. It also renames slide ids to `slide-1`, `slide-2`… and drops CSS comments, so no working names reach the public page. A new icon name needs a drawing added to `ICONS` in the script.
- **Update the Technology deck:** save the Slides source to `0_DECKS/1_Technology (IT) Decks/Enabling an agentic enterprise - source`, then run
  `python tools/export_slides.py "../../1_Technology (IT) Decks/Enabling an agentic enterprise - source" technology/index.html --title "xVector Labs – Technology"`.
- **Customer-facing copy:** the landing page is shown to customers, so it names no audiences, slide counts or drafts, and the first deck is called "Introduction".
- **Thumbnails:** if a deck's first slides change, recapture `assets/thumbs/<deck>-1.webp` and `assets/og.jpg`.
- **After any change in `assets/`:** run `python tools/stamp_assets.py`. It adds a fingerprint of each image to its link in `index.html`, so browsers fetch a changed cover at once instead of showing their saved copy for up to 10 minutes.

All pages carry `noindex`, so search engines skip them, but anyone with a link can open them.
