"""Cover pictures for the three decks and the compounding curve used on the landing page.

Each picture is an inline SVG in a 520x400 box, placed on the cover at right:128px; top:324px
(Technology and Vision: <div class="cv-art"> with the .cv-art rule in deck.css; Introduction:
an inline-styled div in both copies). The landing hero and tools/og.html draw the same curve
from curve(). Edit the drawing here, then paste the new SVG into the covers:

    python tools/cover_art.py <out dir>     # writes intro.svg, tech.svg and vision.svg

card_svg() draws the landing-page card pictures: the same drawings recoloured (CARD_ART) on each
deck's colour, under the deck's cover title. tools/refresh_images.py renders them into
assets/thumbs/; it also writes card-<deck>.svg here for a look.

Colours: navy #0A2A43 page, #1B4A6E / #2F6E9A panels, sky #8FD0F0 lines, blue #1E7FB8,
muted #6F8597, amber #F2B84B = the outcome (the KPI that moves, the enterprise value).
Blue marks what xVector builds and runs; amber marks the outcome.
"""

VISION_SPLIT = 1211  # x where the Vision card turns from blue to amber

NAVY, PANEL, TILE, SKY, BLUE, MUTED, AMBER, GRID = (
    "#0A2A43", "#1B4A6E", "#2F6E9A", "#8FD0F0", "#1E7FB8", "#6F8597", "#F2B84B", "#16405F")


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def curve(scale=1.0, dx=0.0, dy=0.0):
    """The compounding curve: two cubic segments, the second smooth. Returns path d and node points."""
    s = lambda p: (round(p[0] * scale + dx, 1), round(p[1] * scale + dy, 1))
    A, A1, A2, M = (0, 330), (180, 316), (300, 274), (380, 200)
    B1 = (2 * M[0] - A2[0], 2 * M[1] - A2[1])  # reflection, as SVG's S command does
    B2, E = (470, 70), (498, 26)
    d = "M{} {} C {} {}, {} {}, {} {} S {} {}, {} {}".format(*s(A), *s(A1), *s(A2), *s(M), *s(B2), *s(E))
    pts = [bez(A, A1, A2, M, i / 200) for i in range(201)] + [bez(M, B1, B2, E, i / 200) for i in range(1, 201)]
    cum = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        cum.append(cum[-1] + ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
    L = cum[-1]
    def at(f):
        target = f * L
        i = next(k for k, c in enumerate(cum) if c >= target)
        return s(pts[i])
    fr = (0.17, 0.335, 0.5, 0.665, 0.83, 1.0)
    sky = [at(f) for f in fr[:3]]
    amber = [at(f) for f in fr[3:]]
    return d, s(A), s(E), sky, amber


def art_svg(inner, w=520, h=400, extra=""):
    return (f'<svg aria-hidden="true" width="{w}" height="{h}" viewBox="0 0 {w} {h}"{extra} '
            f'xmlns="http://www.w3.org/2000/svg">{inner}</svg>')


# Colours for each picture. COVER is the deck covers (navy slide); CARD_ART recolours the same
# drawings for the landing-page cards, which sit on the deck's own colour. "w" scales line widths
# and dot sizes: the cards are seen at about a fifth of the slide size.
COVER = {
    "intro": {"grid": GRID, "axis": "#3C5A73", "flat": MUTED, "rise": AMBER, "w": 1},
    "tech": {"line": SKY, "panel": PANEL, "tile": TILE, "w": 1},
    "vision": {"line": SKY, "early": NAVY, "late": AMBER, "area": True, "bars": True, "w": 1},
}
CARD_ART = {
    "intro": {"grid": "#DCA843", "axis": "#C8963A", "flat": "#A97A26", "rise": NAVY, "w": 1.8},
    "tech": {"line": "#FFFFFF", "panel": NAVY, "tile": TILE, "w": 1.8},
    "vision": {"line": NAVY, "early": AMBER, "late": NAVY, "area": False, "bars": False, "w": 1.8},
}


def wt(c):
    """Scale a line width or radius by the palette's weight; weight 1 keeps the number as written."""
    return lambda n: f"{n * c['w']:g}"


def intro_art(c=COVER["intro"]):
    k = wt(c)
    g = "".join(f'<path d="M0 {y} H520" stroke="{c["grid"]}" stroke-width="{k(2)}"/>' for y in (70, 160, 250))
    axis = f'<path d="M0 340 H520" stroke="{c["axis"]}" stroke-width="{k(2)}"/>'
    flat = (f'<polyline points="0,286 60,278 120,290 180,280 246,288" fill="none" stroke="{c["flat"]}" '
            f'stroke-width="{k(7)}" stroke-linecap="round" stroke-linejoin="round"/>')
    rise = (f'<polyline points="246,288 320,228 392,148 470,62" fill="none" stroke="{c["rise"]}" '
            f'stroke-width="{k(9)}" stroke-linecap="round" stroke-linejoin="round"/>')
    head = (f'<path d="M424 58 H476 V110" fill="none" stroke="{c["rise"]}" stroke-width="{k(9)}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')
    dot = f'<circle cx="246" cy="288" r="{k(13)}" fill="{c["rise"]}"/>'
    return g + axis + flat + rise + head + dot


def tech_art(c=COVER["tech"]):
    sky, k = c["line"], wt(c)
    apex = f'<rect x="1.5" y="18" width="517" height="66" rx="12" fill="none" stroke="{sky}" stroke-width="{k(3)}"/>'
    line = f'<path d="M48 51 H472" stroke="{sky}" stroke-width="{k(3)}"/>'
    marks = "".join(f'<rect x="{x - 9 * c["w"]:g}" y="{51 - 9 * c["w"]:g}" width="{k(18)}" height="{k(18)}" fill="{sky}" transform="rotate(45 {x} 51)"/>'
                    for x in (60, 160, 260, 360, 460))
    c1 = f'<path d="M260 84 V122" stroke="{sky}" stroke-width="{k(3)}"/>'
    panel = f'<rect x="0" y="122" width="520" height="168" rx="16" fill="{c["panel"]}"/>'
    tiles = "".join(f'<rect x="{x}" y="{y}" width="146" height="52" rx="8" fill="{c["tile"]}"/>'
                    for y in (148, 212) for x in (24, 187, 350))
    c2 = f'<path d="M260 290 V328" stroke="{sky}" stroke-width="{k(3)}"/>'
    w = (520 - 3 * 18) / 4
    systems = "".join(f'<rect x="{1.5 + i * (w + 18):.1f}" y="328" width="{w - 3:.1f}" height="50" rx="8" fill="none" '
                      f'stroke="{sky}" stroke-width="{k(3)}"/>' for i in range(4))
    return apex + line + marks + c1 + panel + tiles + c2 + systems


def vision_art(c=COVER["vision"]):
    d, a, e, sky, amber = curve()
    k = wt(c)
    M = ((sky[-1][0] + amber[0][0]) / 2, 0)
    area = f'<path d="{d} L{e[0]} 352 L{a[0]} 352 Z" fill="{BLUE}" fill-opacity="0.22"/>' if c["area"] else ""
    line = f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-width="{k(6)}" stroke-linecap="round"/>'
    nodes = "".join(f'<circle cx="{x}" cy="{y}" r="{k(12)}" fill="{c["early"]}" stroke="{c["line"]}" stroke-width="{k(5)}"/>'
                    for x, y in sky)
    nodes += "".join(f'<circle cx="{x}" cy="{y}" r="{k(r)}" fill="{c["late"]}"/>' for (x, y), r in zip(amber, (15, 16, 18)))
    bars = (f'<rect x="0" y="366" width="{M[0] - 5:.0f}" height="16" rx="4" fill="{BLUE}"/>'
            f'<rect x="{M[0] + 5:.0f}" y="366" width="{e[0] - M[0] - 5:.0f}" height="16" rx="4" fill="{AMBER}"/>'
            if c["bars"] else "")
    return area + line + nodes + bars


DRAW = {"intro": intro_art, "tech": tech_art, "vision": vision_art}

# Landing-page cards: each deck's cover title (same words and line break as the cover) and picture
# on the deck's colour. Amber = the outcome (Introduction: KPIs that move), blue = what xVector
# builds and runs (Technology), blue into amber = app loops into enterprise value (Vision).
# "bg" lists (x from which the colour runs, colour); Vision's split sits between title and picture.
CARDS = {
    "introduction": {"art": "intro", "title": ("Apps that move", "your KPIs"), "ink": NAVY, "bg": ((0, AMBER),)},
    "technology": {"art": "tech", "title": ("Inside the", "xVector harness"), "ink": "#FFFFFF", "bg": ((0, BLUE),)},
    "vision": {"art": "vision", "title": ("From one app to", "an agentic enterprise"), "ink": "#FFFFFF",
               "bg": ((0, BLUE), (VISION_SPLIT, AMBER))},
}


def card_svg(deck):
    """A deck's card picture for the landing page, 1920x1080, laid out like the cover without logo or subtitle."""
    k = CARDS[deck]
    bg = "".join(f'<rect x="{x}" y="0" width="{1920 - x}" height="1080" fill="{col}"/>' for x, col in k["bg"])
    lines = "".join(f'<text x="128" y="{y}">{t}</text>' for t, y in zip(k["title"], (522, 636)))
    title = (f'<g fill="{k["ink"]}" font-family="Instrument Sans, Arial, sans-serif" font-size="112" '
             f'font-weight="600" letter-spacing="-4.48">{lines}</g>')
    art = f'<g transform="translate(1272 340)">{DRAW[k["art"]](CARD_ART[k["art"]])}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'
            f'{bg}{title}{art}</svg>')


ART = {k: art_svg(f()) for k, f in DRAW.items()}

if __name__ == "__main__":
    import sys
    from pathlib import Path
    if len(sys.argv) != 2:
        raise SystemExit("usage: python tools/cover_art.py <out dir>")
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for k, v in ART.items():
        (out / f"{k}.svg").write_text(v, encoding="utf-8", newline="")
    for k in CARDS:
        (out / f"card-{k}.svg").write_text(card_svg(k), encoding="utf-8", newline="")
    print(f"wrote {', '.join(ART)} and card-{', card-'.join(CARDS)} to {out}; curve:", curve())
