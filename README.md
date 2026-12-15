# xV Decks

The xVector Labs decks, hosted on GitHub Pages: a gateway page with one card per deck.

**Live URL:** https://kiri01-dev.github.io/xv-sales-decks/

**Repo:** https://github.com/kiri01-dev/xv-sales-decks

## What is where

| Path | What |
|---|---|
| `index.html` | Gateway: three cards (Vision, Sales, Technology) |
| `vision/` | Vision deck, exported from the Slides deck "xVector vision: the agentic enterprise, built bottom-up" |
| `sales/` | Sales deck v2 |
| `technology/` | Technology deck, draft (v1 export from 14 Dec 2026) |
| `assets/thumbs/` | Card thumbnails, three slides per deck (960x540 WebP) |
| `assets/og.jpg` | Link-preview image (1200x630) |
| `sales-v1.html` | The July sales deck that used to sit at the root |
| `v2.html` | Redirects to `sales/`, so old links keep working |
| `tools/export_slides.py` | Turns a Slides deck's `project/` files into a standalone page |

Links like `.../#sales` open the gateway with that card highlighted. Each deck has an "All decks" button that goes back to the gateway.

## Updating

Edit, then commit and push to `main`. GitHub Pages rebuilds from the root of that branch.

- **Re-export a Slides deck:** save the deck's `project/deck.json`, `project/deck.css` and `project/slides/*.html`, then run
  `python tools/export_slides.py <path-to-project> vision/index.html --title "xVector Labs – Vision"`.
  It warns about anything it cannot draw outside claude.ai (uploaded pictures, `<x-icon>` and other Slides-only shapes) and leaves speaker notes out.
- **Publish the final Technology deck:** put its export in `technology/index.html`, then in `index.html` remove the `Draft` badge and `data-status="draft"`, and update the slide count. The current Slides version uses `<x-icon>`, which the exporter does not draw yet.
- **Thumbnails:** if a deck's first slides change, recapture `assets/thumbs/<deck>-1..3.webp` and `assets/og.jpg`.

All pages carry `noindex`, so search engines skip them, but anyone with a link can open them.
