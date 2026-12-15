"""Export a claude.ai Slides deck to one standalone HTML page for GitHub Pages.

Input is the deck's `project/` folder as saved from the artifact:
    project/deck.json, project/deck.css, project/slides/<id>.html

Usage:
    python tools/export_slides.py <project-dir> <out.html> [--home ../] [--title "..."]

The page has the same viewer as the Introduction and Technology pages: arrow keys,
click or swipe to move, "All slides" list view (default on phones held upright),
full screen, #N deep links, and print to PDF at 1920x1080, one slide per page. Speaker
notes are left out, and <x-icon> icons are swapped for xVector's own line icons (see ICONS).
--description, --image and --url add the tags that give a shared link its preview.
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
.xv-deck{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;counter-reset:page}
.xv-wrap{position:absolute;width:calc(1920px * var(--s));height:calc(1080px * var(--s));overflow:hidden;
      visibility:hidden;opacity:0;box-shadow:0 0 0 1.5px rgba(255,255,255,.12)}
.xv-wrap.xv-on{visibility:visible;opacity:1}
.xv-box{position:absolute;left:0;top:0;width:1920px;height:1080px;transform:scale(var(--s));transform-origin:0 0}
.xv-box>section{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;
     box-sizing:border-box!important;overflow:hidden;font-size:32px;font-weight:400}

/* Slides tag defaults: h1-h3 and p have set sizes and no margins */
:where(.xv-box) h1{font-size:96px;font-weight:600;margin:0}
:where(.xv-box) h2{font-size:64px;font-weight:600;margin:0}
:where(.xv-box) h3{font-size:44px;font-weight:600;margin:0}
:where(.xv-box) p{margin:0}

/* list view: every slide stacked, page scrolls (default on phones held upright) */
body.xv-list{overflow:auto;background:#0b1118}
body.xv-list .xv-deck{position:static;display:flex;flex-direction:column;align-items:center;gap:14px;padding:14px 0 84px}
body.xv-list .xv-wrap{position:relative;visibility:visible;opacity:1;flex:none}

/* controls */
.xv-bar{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);display:flex;align-items:center;gap:2px;padding:4px;
     background:rgba(0,0,0,.78);color:#fff;border-radius:999px;font:13px/1 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;
     font-variant-numeric:tabular-nums;z-index:10;user-select:none;transition:opacity .25s}
.xv-bar.xv-idle{opacity:0;pointer-events:none}
.xv-bar:focus-within{opacity:1;pointer-events:auto}
.xv-bar{white-space:nowrap;width:max-content}
.xv-deck{touch-action:pan-y pinch-zoom}
.xv-bar button,.xv-bar a{appearance:none;border:0;background:transparent;color:inherit;font:inherit;height:32px;min-width:32px;padding:0 10px;
     border-radius:999px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;text-decoration:none;box-sizing:border-box}
.xv-bar button:hover,.xv-bar a:hover{background:rgba(255,255,255,.14);color:#fff}
.xv-bar .xv-count{padding:0 8px;min-width:58px;text-align:center;opacity:.9}
.xv-bar svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
body.xv-list .xv-bar .xv-nav{display:none}

@media (max-height:500px){
  .xv-bar{bottom:6px;padding:2px}
  .xv-bar button,.xv-bar a{height:24px;min-width:24px;padding:0 8px}
}
/* print or save as PDF: one slide per page at full size */
@page{size:1920px 1080px;margin:0}
@media print{
  html,body{height:auto;overflow:visible;background:none}
  .xv-bar{display:none!important}
  .xv-deck{position:static;display:block}
  .xv-wrap{position:relative;visibility:visible!important;opacity:1!important;width:1920px!important;height:1080px!important;
        box-shadow:none;break-after:page;page-break-after:always;break-inside:avoid}
  .xv-wrap:last-child{break-after:auto;page-break-after:auto}
  .xv-box{transform:none!important}
  *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  body.xv-list{background:none}
  body.xv-list .xv-deck{display:block;padding:0;gap:0}
}
"""

VIEWER_JS = """
(function(){
  var W=1920,H=1080, wraps=[].slice.call(document.querySelectorAll('.xv-wrap')), N=wraps.length, i=0;
  var body=document.body, count=document.getElementById('xv-count'), bar=document.getElementById('xv-bar');
  var listBtn=document.getElementById('xv-list'), listLbl=document.getElementById('xv-listlbl');
  var userChoseMode=false;
  function phoneUpright(){ return window.innerWidth<820 && window.innerHeight>window.innerWidth; }
  function fit(){
    var s;
    if(body.classList.contains('xv-list')){ s=Math.min(window.innerWidth-16, 1200)/W; }
    else { s=Math.min(window.innerWidth/W, window.innerHeight/H); }
    document.documentElement.style.setProperty('--s', s);
  }
  function show(n, fromHash){
    i=Math.max(0, Math.min(N-1, n));
    wraps.forEach(function(w,k){ w.classList.toggle('xv-on', k===i); });
    count.textContent=(i+1)+' / '+N;
    if(!fromHash){ try{ history.replaceState(null,'','#'+(i+1)); }catch(e){} }
  }
  // the slide being read in list view: the topmost one that is at least half on screen
  function inView(){
    for(var k=0;k<N;k++){ var r=wraps[k].getBoundingClientRect(); if(r.top+r.height/2>=0) return k; }
    return N-1;
  }
  var seen=0;
  function setList(on){
    if(!on && body.classList.contains('xv-list')) i=seen;
    body.classList.toggle('xv-list', on);
    listLbl.textContent = on ? 'One slide' : 'All slides';
    fit();
    if(on){ seen=i; wraps[i].scrollIntoView({block:'start'}); } else { show(i); }
  }
  function next(){ show(i+1); } function prev(){ show(i-1); }
  document.getElementById('xv-prev').onclick=function(e){ e.stopPropagation(); prev(); };
  document.getElementById('xv-next').onclick=function(e){ e.stopPropagation(); next(); };
  listBtn.onclick=function(e){ e.stopPropagation(); userChoseMode=true; setList(!body.classList.contains('xv-list')); };
  document.getElementById('xv-full').onclick=function(e){
    e.stopPropagation();
    var d=document, el=d.documentElement;
    if(d.fullscreenElement||d.webkitFullscreenElement){ (d.exitFullscreen||d.webkitExitFullscreen).call(d); }
    else if(el.requestFullscreen){ el.requestFullscreen(); } else if(el.webkitRequestFullscreen){ el.webkitRequestFullscreen(); }
  };
  document.addEventListener('keydown', function(e){
    if(e.metaKey||e.ctrlKey||e.altKey) return;
    var k=e.key;
    if((k===' '||k==='Enter') && e.target.closest && e.target.closest('a,button,input,textarea,select')) return;
    wake();
    if(body.classList.contains('xv-list')){ if(k==='Escape'){ setList(false); } return; }
    if(k==='ArrowRight'||k==='PageDown'||k===' '||k==='Enter'){ e.preventDefault(); next(); }
    else if(k==='ArrowLeft'||k==='PageUp'||k==='Backspace'){ e.preventDefault(); prev(); }
    else if(k==='Home'){ show(0); } else if(k==='End'){ show(N-1); }
    else if(k==='f'||k==='F'){ document.getElementById('xv-full').click(); }
  });
  document.querySelector('.xv-deck').addEventListener('click', function(e){
    if(body.classList.contains('xv-list')) return;
    if(e.target.closest('a')) return;
    if(e.clientX > window.innerWidth*0.35) next(); else prev();
  });
  var x0=null, y0=null;
  document.addEventListener('touchstart', function(e){ if(e.touches.length===1){ x0=e.touches[0].clientX; y0=e.touches[0].clientY; } }, {passive:true});
  document.addEventListener('touchend', function(e){
    if(x0===null || body.classList.contains('xv-list')) return;
    var dx=e.changedTouches[0].clientX-x0, dy=e.changedTouches[0].clientY-y0; x0=null;
    if(Math.abs(dx)>40 && Math.abs(dx)>Math.abs(dy)){ if(e.cancelable) e.preventDefault(); if(dx<0) next(); else prev(); }
  });
  var t=null; function wake(){ bar.classList.remove('xv-idle'); clearTimeout(t); t=setTimeout(function(){ bar.classList.add('xv-idle'); }, 2500); }
  document.addEventListener('mousemove', wake); bar.addEventListener('focusin', wake);
  window.addEventListener('scroll', function(){ if(body.classList.contains('xv-list')) seen=inView(); }, {passive:true});
  document.addEventListener('touchstart', wake, {passive:true}); window.addEventListener('scroll', wake, {passive:true});
  window.addEventListener('resize', function(){ if(!userChoseMode){ var want=phoneUpright(); if(want!==body.classList.contains('xv-list')) setList(want); } fit(); });
  function fromHash(){
    var h=location.hash.slice(1); if(!h) return;
    var n=parseInt(h,10), ok=String(n)===h && n>=1 && n<=N;
    show(isNaN(n) ? 0 : n-1, ok);
  }
  window.addEventListener('hashchange', fromHash);
  if(location.hash){ fromHash(); } else { show(0, true); }
  if(phoneUpright()) setList(true); else fit();
  wake();
})();
"""

# The landing page's tab icon: xV on a navy disc
FAVICON = (
    "<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Ccircle cx='32' cy='32' r='32' fill='%230A2A43'/%3E%3Ctext x='32' y='41' text-anchor='middle' "
    "font-family='Arial' font-weight='700' font-size='26' fill='%23fff'%3ExV%3C/text%3E%3C/svg%3E\">"
)

BAR_HTML = """<div class="xv-bar" id="xv-bar">
  <a class="xv-home" href="{home}" title="Home"><svg viewBox="0 0 24 24"><path d="M3.5 11 12 4l8.5 7"/><path d="M6 9.5V20h4.5v-5.5h3V20H18V9.5"/></svg>Home</a>
  <button class="xv-nav" id="xv-prev" title="Previous (&#8592;)" aria-label="Previous slide"><svg viewBox="0 0 24 24"><path d="M15 6l-6 6 6 6"/></svg></button>
  <span class="xv-count xv-nav" id="xv-count" aria-live="polite">1 / {n}</span>
  <button class="xv-nav" id="xv-next" title="Next (&#8594;)" aria-label="Next slide"><svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg></button>
  <button id="xv-list" title="Switch view"><svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="6" rx="1.5"/><rect x="4" y="14" width="16" height="6" rx="1.5"/></svg><span id="xv-listlbl">All slides</span></button>
  <button class="xv-nav" id="xv-full" title="Full screen (F)" aria-label="Full screen"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>
</div>"""

# <x-icon> draws from claude.ai's own icon font, which must not be copied onto a public site.
# These are xVector's own line icons (24x24, stroke 2) that stand in for it, by icon name.
ICONS = {
    "Activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "Book": '<path d="M12 6.5C10 5 7 4.5 3 4.5v14c4 0 7 .5 9 2 2-1.5 5-2 9-2v-14c-4 0-7 .5-9 2z"/><path d="M12 6.5v14"/>',
    "Chart": '<path d="M4 4v16h16"/><path d="M8.5 16v-5"/><path d="M13 16V8"/><path d="M17.5 16v-3"/>',
    "Database": '<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13"/>'
    '<path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "Home": '<path d="M3.5 11 12 4l8.5 7"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5.5h4V20"/>',
    "Lightbulb": '<path d="M9.5 18h5"/><path d="M10.5 21h3"/>'
    '<path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.3 1 2.1h5c0-.8.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    "Link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3A4 4 0 0 0 13 5.3l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "Lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11"/>',
    "Search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "Settings": '<path d="M19.3 10.5 21.5 10.8 21.5 13.2 19.3 13.5 18.2 16.1 19.6 17.9 17.9 19.6 16.1 18.2 13.5 19.3 13.2 21.5 '
    '10.8 21.5 10.5 19.3 7.9 18.2 6.1 19.6 4.4 17.9 5.8 16.1 4.7 13.5 2.5 13.2 2.5 10.8 4.7 10.5 5.8 7.9 4.4 6.1 6.1 4.4 '
    '7.9 5.8 10.5 4.7 10.8 2.5 13.2 2.5 13.5 4.7 16.1 5.8 17.9 4.4 19.6 6.1 18.2 7.9Z"/><circle cx="12" cy="12" r="3"/>',
    "Tool": '<path d="M14.5 3.5a5 5 0 0 0-4.3 7.2L3.8 17.1a2.2 2.2 0 0 0 3.1 3.1l6.4-6.4a5 5 0 0 0 7.2-4.3l-3 1.5-2.5-1-1-2.5z"/>',
    "Users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20v-.5A5.5 5.5 0 0 1 8 14h2a5.5 5.5 0 0 1 5.5 5.5v.5"/>'
    '<path d="M15.5 4.7a3.5 3.5 0 0 1 0 6.6"/><path d="M18 14.2a5.5 5.5 0 0 1 3.5 5.1v.7"/>',
    "Verified": '<path d="M12 3 19.5 6v6c0 4.3-3.2 8.1-7.5 9-4.3-.9-7.5-4.7-7.5-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
}
ICON_RE = re.compile(r"<x-icon\b([^>]*?)/?>(?:\s*</x-icon>)?", re.I)
ATTR_RE = re.compile(r'\b(name|class|style)\s*=\s*"([^"]*)"', re.I)


def swap_icons(sid: str, body: str, warnings: list[str]) -> str:
    def repl(m: re.Match) -> str:
        attrs = {k.lower(): v for k, v in ATTR_RE.findall(m.group(1))}
        name = attrs.get("name", "")
        if name not in ICONS:
            warnings.append(f"{sid}: no stand-in for icon {name!r}; left out")
            return ""
        extra = "".join(
            f' {k}="{html.escape(html.unescape(attrs[k]), quote=True)}"' for k in ("class", "style") if k in attrs
        )
        return (
            f'<svg{extra} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'
        )

    return ICON_RE.sub(repl, body)


ASIDE_RE = re.compile(r"<aside\b.*?</aside>", re.S | re.I)
SECTION_OPEN_RE = re.compile(r"<section\b[^>]*>", re.I)
HIDDEN_RE = re.compile(r"\shidden(\s|=|>|/)", re.I)
HEAD_RE = re.compile(r"<(h[12])\b[^>]*>(.*?)</\1>", re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")
SECTION_ID_RE = re.compile(r'(<section\b[^>]*?\bid=")[^"]*(")', re.I)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)


class ExportError(Exception):
    pass


def slide_label(slide_html: str, fallback: str) -> str:
    m = HEAD_RE.search(slide_html)
    if not m:
        return fallback
    text = html.unescape(TAG_RE.sub(" ", m.group(2)))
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
        if re.search(r"<x-(shape|connector|embed)\b", raw, re.I):
            warnings.append(f"{sid}: uses a Slides-only element (<x-shape>, <x-connector>, <x-embed>) that this export does not draw")
        body = swap_icons(sid, ASIDE_RE.sub("", raw), warnings)
        slides.append((sid, body))
    if not slides:
        raise ExportError("No visible slides")
    return deck, slides, warnings


def build_page(
    deck: dict, css: str, slides: list[tuple[str, str]], title: str, home: str,
    description: str = "", image: str = "", url: str = "",
) -> str:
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
        # Slide ids are the author's working names; the public page numbers them instead.
        body = SECTION_ID_RE.sub(rf"\g<1>slide-{k + 1}\g<2>", body, count=1)
        wraps.append(
            f'<div class="xv-wrap" data-i="{k}" aria-roledescription="slide" aria-label="{label}"><div class="xv-box">\n'
            f"{body}\n</div></div>"
        )

    esc_title = html.escape(title)
    meta = FAVICON + "\n"
    if description:
        meta += f'<meta name="description" content="{html.escape(description, quote=True)}">\n'
    if image:
        meta += (
            '<meta property="og:type" content="website">\n'
            f'<meta property="og:title" content="{esc_title}">\n'
            + (f'<meta property="og:description" content="{html.escape(description, quote=True)}">\n' if description else "")
            + (f'<meta property="og:url" content="{html.escape(url, quote=True)}">\n' if url else "")
            + f'<meta property="og:image" content="{html.escape(image, quote=True)}">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc_title}</title>
<meta name="robots" content="noindex">
{meta}{preconnect}{font_links}
<style>
{VIEWER_CSS}
/* deck styles, as in the Slides deck */
{css}
</style>
</head>
<body>
<main class="xv-deck" aria-roledescription="carousel" aria-label="{esc_title}">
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
    ap.add_argument("--home", default="../", help="link for the Home button (default ../)")
    ap.add_argument("--title", help="page title (default: the deck's title)")
    ap.add_argument("--description", default="", help="one line for search results and link previews")
    ap.add_argument("--image", default="", help="absolute URL of the link-preview image (adds og and twitter tags)")
    ap.add_argument("--url", default="", help="absolute URL of the page, for og:url")
    args = ap.parse_args()

    try:
        deck, slides, warnings = load_slides(args.project)
        css_path = args.project / "deck.css"
        css = css_path.read_text(encoding="utf-8") if css_path.is_file() else ""
        css = CSS_COMMENT_RE.sub("", css)  # authors' notes stay out of the public page
        if "</style" in css.lower():
            raise ExportError("deck.css contains '</style'; refusing to inline it")
        title = args.title or deck.get("title") or "Deck"
        page = build_page(deck, css, slides, title, args.home, args.description, args.image, args.url)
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
