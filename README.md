# xVector decks

The xVector Labs decks, hosted on GitHub Pages: a gateway page with one card per deck.

**Live URL:** https://kiri01-dev.github.io/xvector/

**Repo:** https://github.com/kiri01-dev/xvector

The old address, `kiri01-dev.github.io/xv-sales-decks/`, is a separate repo that only forwards to this site, so links sent before the rename keep working.

## What is where

| Path | What |
|---|---|
| `index.html` | Landing page: three cards (Introduction, Technology, Vision) |
| `introduction/` | Introduction deck, a hand-kept copy of the claude.ai deck "xVector Introduction" (version 1797356170-5f0f, 15 Dec 2026); apply each slide edit to both |
| `vision/` | Vision deck, exported from the Slides deck "xVector vision: the agentic enterprise, built bottom-up" (version 1797356285-4000, 15 Dec 2026) |
| `technology/` | Technology deck, exported from the Slides deck "Enabling an agentic enterprise" (version 1797356281-2e96, 15 Dec 2026) |
| `assets/thumbs/` | Card covers, one per deck (960x540 WebP) |
| `assets/og.jpg` | The landing page's link-preview image (1200x630): the hero line and the three card covers. Made from `tools/og.html` |
| `assets/og-introduction.jpg`, `og-technology.jpg`, `og-vision.jpg` | Each deck's link-preview image (1200x630): its cover, centred on navy |
| `archive/introduction-2026-07.html` | Forwards the old July deck link to `introduction/` (the July deck itself is in `0_DECKS/1_Sales Decks/archive/`) |
| `v2.html` | Redirects to `introduction/` |
| `tools/export_slides.py` | Turns a Slides deck's `project/` files into a standalone page |
| `tools/stamp_assets.py` | Adds a fingerprint to each image link in `index.html` and the deck pages so changed images show at once |
| `tools/og.html` | The layout of `assets/og.jpg` |
| `_config.yml` | Tells GitHub Pages not to serve this README or `tools/` |

Links like `.../#introduction` open the gateway with that card highlighted. Each deck has a Home button that goes back to the landing page.

## Updating

Edit, then commit and push to `main`. GitHub Pages rebuilds from the root of that branch.

- **Re-export a Slides deck:** save the deck's `project/deck.json`, `project/deck.css` and `project/slides/*.html`, then run
  `python tools/export_slides.py <path-to-project> <deck>/index.html --title ... --description ... --image ... --url ...`.
  `--description`, `--image` and `--url` add the meta description and the og and twitter tags that link previews use.
  It swaps each `<x-icon>` for one of xVector's own line icons (claude.ai's icon font must not be copied onto a public site), warns about anything else it cannot draw outside claude.ai (uploaded pictures, `<x-shape>` and other Slides-only shapes) and leaves speaker notes out. It also renames slide ids to `slide-1`, `slide-2`… and drops CSS comments, so no working names reach the public page. A new icon name needs a drawing added to `ICONS` in the script.
- **Update the Technology deck:** its Slides source in `0_DECKS/1_Technology (IT) Decks/Enabling an agentic enterprise - source` refreshes each time Claude publishes the deck. Then run
  `python tools/export_slides.py "../../1_Technology (IT) Decks/Enabling an agentic enterprise - source" technology/index.html --title "xVector Labs – Technology" --description "Your data, the platform, governance and cost, and jobs that learn." --image "https://kiri01-dev.github.io/xvector/assets/og-technology.jpg" --url "https://kiri01-dev.github.io/xvector/technology/"`.
- **Update the Vision deck:** save the Slides source to `0_DECKS/1_Investor Decks/xVector Vision Deck - source`, then run
  `python tools/export_slides.py "../../1_Investor Decks/xVector Vision Deck - source" vision/index.html --title "xVector Labs – Vision" --description "How value compounds from one app to an agentic enterprise." --image "https://kiri01-dev.github.io/xvector/assets/og-vision.jpg" --url "https://kiri01-dev.github.io/xvector/vision/"`.
- **Customer-facing copy:** the landing page is shown to customers, so it names no audiences, slide counts or drafts, and the first deck is called "Introduction".
- **Thumbnails and link previews:** if a deck's cover changes, recapture `assets/thumbs/<deck>-1.webp` (slide 1 at 960x540, WebP) and `assets/og-<deck>.jpg` (slide 1 at 1120x630, centred on a 1200x630 navy #0A2A43 background). Then open `tools/og.html` at 1200x630 and save a screenshot as `assets/og.jpg`.
- **After any change in `assets/`, and after each re-export:** run `python tools/stamp_assets.py`. It adds a fingerprint of each image to its link in `index.html` and the deck pages, so browsers fetch a changed cover at once instead of showing their saved copy for up to 10 minutes.

All pages carry `noindex`, so search engines skip them, but anyone with a link can open them.
