"""Export a claude.ai Slides deck to one standalone HTML page for GitHub Pages.

Input is the deck's `project/` folder as saved from the artifact:
    project/deck.json, project/deck.css, project/slides/<id>.html

Usage:
    python tools/export_slides.py <project-dir> <out.html> [--home ../] [--title "..."]

The page has the same viewer as the Introduction and Technology pages: arrow keys,
click or swipe to move, "All slides" list view (default on phones held upright),
full screen, #N deep links, and print to PDF at 1920x1080. Speaker notes are left out.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
FONT_HREF_PREFIX = "https://fonts.googleapis.com/css2?"

VIEWER_CSS = """
html,body{margin:0;padding:0;height:100%;background:#000}
body{overflow:hidden;-webkit-tap-highlight-color:transparent}

/* every slide is authored at 1920x1080 and scaled by --s */
.deck{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;counter-reset:page}
.wrap{position:absolute;width:calc(1920px * var(--s));height:calc(1080px * var(--s));overflow:hidden;
      visibility:hidden;opacity:0;box-shadow:0 0 0 1.5px rgba(255,255,255,.12)}
.wrap.on{visibility:visible;opacity:1}
.box{position:absolute;left:0;top:0;width:1920px;height:1080px;transform:scale(var(--s));transform-origin:0 0}
.box>section{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;
     box-sizing:border-box!important;overflow:hidden;font-size:32px;font-weight:400}

/* Slides tag defaults: h1-h3 and p have set sizes and no margins */
:where(.box) h1{font-size:96px;font-weight:600;margin:0}
:where(.box) h2{font-size:64px;font-weight:600;margin:0}
:where(.box) h3{font-size:44px;font-weight:600;margin:0}
:where(.box) p{margin:0}

/* list view: every slide stacked, page scrolls (default on phones held upright) */
body.list{overflow:auto;background:#0b1118}
body.list .deck{position:static;display:flex;flex-direction:column;align-items:center;gap:14px;padding:14px 0 84px}
body.list .wrap{position:relative;visibility:visible;opacity:1;flex:none}

/* controls */
.bar{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);display:flex;align-items:center;gap:2px;padding:4px;
     background:rgba(0,0,0,.78);color:#fff;border-radius:999px;font:13px/1 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;
     font-variant-numeric:tabular-nums;z-index:10;user-select:none;transition:opacity .25s}
.bar.idle{opacity:0;pointer-events:none}
.bar button,.bar a{appearance:none;border:0;background:transparent;color:inherit;font:inherit;height:32px;min-width:32px;padding:0 10px;
     border-radius:999px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;text-decoration:none;box-sizing:border-box}
.bar button:hover,.bar a:hover{background:rgba(255,255,255,.14);color:#fff}
.bar .count{padding:0 8px;min-width:58px;text-align:center;opacity:.9}
.bar svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
body.list .bar .nav{display:none}

/* print or save as PDF: one slide per page at full size */
@page{size:1920px 1080px;margin:0}
@media print{
  html,body{height:auto;overflow:visible;background:none}
  .bar{display:none!important}
  .deck{position:static;display:block}
  .wrap{position:relative;visibility:visible!important;opacity:1!important;width:1920px!important;height:1080px!important;
        box-shadow:none;break-after:page;page-break-after:always;break-inside:avoid}
  .wrap:last-child{break-after:auto;page-break-after:auto}
  .box{transform:none!important}
}
"""

VIEWER_JS = """
(function(){
  var W=1920,H=1080, wraps=[].slice.call(document.querySelectorAll('.wrap')), N=wraps.length, i=0;
  var body=document.body, count=document.getElementById('count'), bar=document.getElementById('bar');
  var listBtn=document.getElementById('list'), listLbl=document.getElementById('listlbl');
  var userChoseMode=false;
  function phoneUpright(){ return window.innerWidth<820 && window.innerHeight>window.innerWidth; }
  function fit(){
    var s;
    if(body.classList.contains('list')){ s=Math.min(window.innerWidth-16, 1200)/W; }
    else { s=Math.min(window.innerWidth/W, window.innerHeight/H); }
    document.documentElement.style.setProperty('--s', s);
  }
  function show(n, fromHash){
    i=Math.max(0, Math.min(N-1, n));
    wraps.forEach(function(w,k){ w.classList.toggle('on', k===i); });
    count.textContent=(i+1)+' / '+N;
    if(!fromHash){ try{ history.replaceState(null,'','#'+(i+1)); }catch(e){} }
  }
  function setList(on){
    body.classList.toggle('list', on);
    listLbl.textContent = on ? 'One slide' : 'All slides';
    fit();
    if(on){ wraps[i].scrollIntoView({block:'start'}); } else { show(i); }
  }
  function next(){ show(i+1); } function prev(){ show(i-1); }
  document.getElementById('prev').onclick=function(e){ e.stopPropagation(); prev(); };
  document.getElementById('next').onclick=function(e){ e.stopPropagation(); next(); };
  listBtn.onclick=function(e){ e.stopPropagation(); userChoseMode=true; setList(!body.classList.contains('list')); };
  document.getElementById('full').onclick=function(e){
    e.stopPropagation();
    var d=document, el=d.documentElement;
    if(d.fullscreenElement||d.webkitFullscreenElement){ (d.exitFullscreen||d.webkitExitFullscreen).call(d); }
    else if(el.requestFullscreen){ el.requestFullscreen(); } else if(el.webkitRequestFullscreen){ el.webkitRequestFullscreen(); }
  };
  document.addEventListener('keydown', function(e){
    if(e.metaKey||e.ctrlKey||e.altKey) return;
    var k=e.key;
    if(body.classList.contains('list')){ if(k==='Escape'){ setList(false); } return; }
    if(k==='ArrowRight'||k==='PageDown'||k===' '||k==='Enter'){ e.preventDefault(); next(); }
    else if(k==='ArrowLeft'||k==='PageUp'||k==='Backspace'){ e.preventDefault(); prev(); }
    else if(k==='Home'){ show(0); } else if(k==='End'){ show(N-1); }
    else if(k==='f'||k==='F'){ document.getElementById('full').click(); }
    wake();
  });
  document.querySelector('.deck').addEventListener('click', function(e){
    if(body.classList.contains('list')) return;
    if(e.target.closest('a')) return;
    if(e.clientX > window.innerWidth*0.35) next(); else prev();
  });
  var x0=null, y0=null;
  document.addEventListener('touchstart', function(e){ if(e.touches.length===1){ x0=e.touches[0].clientX; y0=e.touches[0].clientY; } }, {passive:true});
  document.addEventListener('touchend', function(e){
    if(x0===null || body.classList.contains('list')) return;
    var dx=e.changedTouches[0].clientX-x0, dy=e.changedTouches[0].clientY-y0; x0=null;
    if(Math.abs(dx)>40 && Math.abs(dx)>Math.abs(dy)){ e.preventDefault(); if(dx<0) next(); else prev(); }
  });
  var t=null; function wake(){ bar.classList.remove('idle'); clearTimeout(t); t=setTimeout(function(){ bar.classList.add('idle'); }, 2500); }
  document.addEventListener('mousemove', wake); document.addEventListener('touchstart', wake, {passive:true}); window.addEventListener('scroll', wake, {passive:true});
  window.addEventListener('resize', function(){ if(!userChoseMode){ var want=phoneUpright(); if(want!==body.classList.contains('list')) setList(want); } fit(); });
  window.addEventListener('hashchange', function(){ var n=parseInt(location.hash.slice(1),10); if(n) show(n-1, true); });
  var start=parseInt(location.hash.slice(1),10); show(start ? start-1 : 0, true);
  if(phoneUpright()) setList(true); else fit();
  wake();
})();
"""

BAR_HTML = """<div class="bar" id="bar">
  <a class="home" href="{home}" title="All decks"><svg viewBox="0 0 24 24"><rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/></svg>All decks</a>
  <button class="nav" id="prev" title="Previous (&#8592;)" aria-label="Previous slide"><svg viewBox="0 0 24 24"><path d="M15 6l-6 6 6 6"/></svg></button>
  <span class="count nav" id="count" aria-live="polite">1 / {n}</span>
  <button class="nav" id="next" title="Next (&#8594;)" aria-label="Next slide"><svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg></button>
  <button id="list" title="Switch view"><svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="6" rx="1.5"/><rect x="4" y="14" width="16" height="6" rx="1.5"/></svg><span id="listlbl">All slides</span></button>
  <button class="nav" id="full" title="Full screen (F)" aria-label="Full screen"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>
</div>"""

ASIDE_RE = re.compile(r"<aside\b.*?</aside>", re.S | re.I)
SECTION_OPEN_RE = re.compile(r"<section\b[^>]*>", re.I)
HIDDEN_RE = re.compile(r"\shidden(\s|=|>|/)", re.I)
H1_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")


class ExportError(Exception):
    pass


def slide_label(slide_html: str, fallback: str) -> str:
    m = H1_RE.search(slide_html)
    if not m:
        return fallback
    text = html.unescape(TAG_RE.sub(" ", m.group(1)))
    text = " ".join(text.split())
    return text or fallback


def load_slides(project: Path) -> tuple[dict, list[tuple[str, str]], list[str]]:
    index_path = project / "deck.json"
    if not index_path.is_file():
        raise ExportError(f"No deck.json in {project}")
    deck = json.loads(index_path.read_text(encoding="utf-8"))
    order = deck.get("order") or []
    if not order:
        raise ExportError("deck.json has an empty order")

    slides_dir = project / "slides"
    listed = []
    for sid in order:
        if not isinstance(sid, str) or not ID_RE.match(sid):
            raise ExportError(f"Slide id {sid!r} is not a plain id; refusing to build a path from it")
        listed.append(sid)
    # A slide file that order leaves out still shows, last (Slides rule).
    extra = sorted(p.stem for p in slides_dir.glob("*.html") if p.stem not in listed and ID_RE.match(p.stem))

    slides, warnings = [], []
    for sid in listed + extra:
        path = slides_dir / f"{sid}.html"
        if not path.is_file():
            warnings.append(f"{sid}: listed in order but no file; skipped")
            continue
        raw = path.read_text(encoding="utf-8").strip()
        opening = SECTION_OPEN_RE.search(raw)
        if not opening:
            raise ExportError(f"{sid}: no <section> found")
        if HIDDEN_RE.search(opening.group(0)):
            warnings.append(f"{sid}: hidden slide; skipped")
            continue
        if re.search(r"<script\b", raw, re.I):
            raise ExportError(f"{sid}: contains a <script>; refusing to publish it")
        if "/_blob/" in raw:
            warnings.append(f"{sid}: uses an uploaded picture (/_blob/) that will not load outside claude.ai")
        if re.search(r"<x-(icon|shape|connector|embed)\b", raw, re.I):
            warnings.append(f"{sid}: uses a Slides-only element (<x-icon>, <x-shape>, ...) that this export does not draw")
        body = ASIDE_RE.sub("", raw)
        slides.append((sid, body))
    if not slides:
        raise ExportError("No visible slides")
    return deck, slides, warnings


def build_page(deck: dict, css: str, slides: list[tuple[str, str]], title: str, home: str) -> str:
    n = len(slides)
    links = []
    for face in (deck.get("faces") or {}).values():
        href = face.get("href") if isinstance(face, dict) else None
        if isinstance(href, str) and href.startswith(FONT_HREF_PREFIX):
            links.append(f'<link rel="stylesheet" href="{html.escape(href, quote=True)}">')
    font_links = "\n".join(links)
    preconnect = (
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        if links
        else ""
    )

    wraps = []
    for k, (sid, body) in enumerate(slides):
        label = html.escape(f"{k + 1} of {n}: {slide_label(body, sid)}", quote=True)
        wraps.append(
            f'<div class="wrap" data-i="{k}" aria-roledescription="slide" aria-label="{label}"><div class="box">\n'
            f"{body}\n</div></div>"
        )

    esc_title = html.escape(title)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc_title}</title>
<meta name="robots" content="noindex">
{preconnect}{font_links}
<style>
{VIEWER_CSS}
/* deck styles, as in the Slides deck */
{css}
</style>
</head>
<body>
<main class="deck" aria-roledescription="carousel" aria-label="{esc_title}">
{chr(10).join(wraps)}
</main>
{BAR_HTML.format(home=html.escape(home, quote=True), n=n)}
<script>{VIEWER_JS}</script>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the deck's project/ folder")
    ap.add_argument("out", type=Path, help="HTML file to write")
    ap.add_argument("--home", default="../", help="link for the 'All decks' button (default ../)")
    ap.add_argument("--title", help="page title (default: the deck's title)")
    args = ap.parse_args()

    try:
        deck, slides, warnings = load_slides(args.project)
        css_path = args.project / "deck.css"
        css = css_path.read_text(encoding="utf-8") if css_path.is_file() else ""
        if "</style" in css.lower():
            raise ExportError("deck.css contains '</style'; refusing to inline it")
        title = args.title or deck.get("title") or "Deck"
        page = build_page(deck, css, slides, title, args.home)
    except (ExportError, json.JSONDecodeError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(page, encoding="utf-8")
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    print(f"wrote {args.out} ({len(slides)} slides, {len(page) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
