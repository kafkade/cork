"""Generate the cork brand assets and the preview page.

Run from the repository root (see brand/brand-guidelines.md, "Regenerating"):

    python3 -m venv /tmp/cork-brand
    /tmp/cork-brand/bin/pip install -r brand/requirements.txt
    /tmp/cork-brand/bin/python brand/build.py

The shared tile, wordmark, lockups, app icons, banner, and preview come from the
kafkade_brand package (kafkade/brand); this file holds only cork's mark, colours, and copy.
Writes SVGs to brand/assets/ and brand/social/, brand/preview.html, and brand/fonts/.
"""
import math
import pathlib

from kafkade_brand import App, C, TILE, build, circle_path

C = {**C, "stone": "#B7B5AC", "stoneLight": "#CECDC3"}

# The interrupted scroll on the 1024 grid (see brand-guidelines.md, "The mark").
SW = 96                  # the scroll line: the family stroke, round caps
DOT = 100                # ember dot radius, as rook and kento
CLEAR = 156              # the clearing round the dot: the family's 56-unit gap
X, DY = 512, 560         # the line's centre line; the dot sits a little below centre
Y0, Y1 = 228, 796        # cap centres, so the line spans 180–844
h = SW / 2
YA = DY - math.sqrt(CLEAR ** 2 - h ** 2)   # where the line meets the clearing, above …
YB = DY + math.sqrt(CLEAR ** 2 - h ** 2)   # … and below

# One path, two pieces: each ends in a concave arc of the clearing, so the gap is real
# geometry and shows whatever is behind (tile, wallpaper, glass).
LINE = (f"M{X - h:.1f} {Y0} A{h} {h} 0 0 1 {X + h:.1f} {Y0} V{YA:.2f} "
        f"A{CLEAR} {CLEAR} 0 0 0 {X - h:.1f} {YA:.2f} Z "
        f"M{X - h:.1f} {YB:.2f} A{CLEAR} {CLEAR} 0 0 0 {X + h:.1f} {YB:.2f} V{Y1} "
        f"A{h} {h} 0 0 1 {X - h:.1f} {Y1} Z")
DOT_PATH = circle_path(X, DY, DOT)


def glyph(ink, dot, ink_opacity=1.0, shadow=False):
    """One geometry for every appearance."""
    f = ' filter="url(#lift)"' if shadow else ""
    return (f'<g{f}><path d="{LINE}" fill="{ink}" opacity="{ink_opacity}"/>'
            f'<path d="{DOT_PATH}" fill="{dot}"/></g>')


CONSTRUCTION = f'''<svg viewBox="0 0 1024 1024" role="img" aria-label="Construction grid of the cork glyph">
        <path d="{TILE}" fill="{C["paper2"]}" stroke="{C["hair"]}" stroke-width="3"/>
        <g stroke="{C["ember"]}" stroke-width="2" stroke-dasharray="8 8" opacity=".7" fill="none">
          <line x1="0" y1="512" x2="1024" y2="512"/><line x1="512" y1="0" x2="512" y2="1024"/>
          <circle cx="{X}" cy="{DY}" r="{CLEAR}"/>
          <line x1="300" y1="180" x2="724" y2="180"/><line x1="300" y1="844" x2="724" y2="844"/>
        </g>
        {glyph(C["ink2"], C["ember"])}
        <g font-family="IBM Plex Mono" font-size="26" fill="{C["muted"]}">
          <text x="724" y="170" text-anchor="end">line 96 · 180–844</text>
          <text x="{X + CLEAR + 24}" y="{DY + 9}">clearing r {CLEAR}</text>
          <text x="{X + CLEAR + 24}" y="{DY + 45}">dot r {DOT}</text>
        </g>
      </svg>'''

RULES = "\n        ".join([
    "<li><b>The scroll</b><span>One vertical line of the family's 96-unit stroke with round caps, spanning 180–844: the feed you'd keep scrolling.</span></li>",
    "<li><b>The interruption</b><span>A clearing of radius 156 cuts the line, the family's 56-unit gap round the dot. It is real geometry, not a painted disc, so it shows the tile, the wallpaper, or the glass behind.</span></li>",
    "<li><b>The dot</b><span>The kafkade signature, a little below centre: you, standing in the scroll and holding it still. Ember is 3.1 : 1 on stone, so it needs no paper seat.</span></li>",
])

build(App(
    name="cork",
    root=pathlib.Path(__file__).parent,
    glyph=glyph,
    tile=C["stone"],
    tile_light=C["stoneLight"],
    tile_name="stone",
    light=(C["ink2"], C["ember"]),
    dimensional=("#C8C6BD", "#A9A79F", "#3A3936"),
    lockups=[
        ("horizontal-paper", "light", C["ink"], C["muted"], False),
        ("horizontal-night", "dark", C["paper"], "#878580", False),
        ("stacked-paper", "light", C["ink"], C["muted"], True),
        ("stacked-night", "dark", C["paper"], "#878580", True),
        ("horizontal-stone", "dark", C["ink"], "#575653", False),
    ],
    layers={
        "line.svg": f'<path d="{LINE}" fill="{C["ink2"]}"/>',
        "dot.svg": f'<path d="{DOT_PATH}" fill="{C["ember"]}"/>',
    },
    tinted_body=(
        f'<path d="{LINE}" style="fill:var(--tfg,#D6D4CC)" opacity=".82"/>'
        f'<path d="{DOT_PATH}" style="fill:var(--tfg,#D6D4CC);filter:brightness(1.12)"/>'),
    swatches=[
        ("Stone", C["stone"], "Light tile. cork's own colour", "ink"),
        ("Ink", C["ink2"], "Glyph on stone", "paper"),
        ("Light stone", C["stoneLight"], "Glyph on dark", "ink"),
        ("Ember", C["ember"], "The kafkade dot · light", "paper"),
        ("Ember, dark", C["emberDark"], "The kafkade dot · dark", "paper"),
        ("Night", C["night2"], "Dark tile", "paper"),
        ("Paper", C["paper"], "Ground · wordmark on dark", "ink"),
    ],
    tints=[("Graphite", "#D6D4CC", "#2B2A29"), ("Ember", "#E8857B", "#2E1513"),
           ("Blue", "#9BC1E8", "#111C2C"), ("Ochre", "#E8C25A", "#2A2108"), ("Olive", "#B5C46E", "#1E2602")],
    tagline="A pause between you and the scroll. Private, calm, and free.",
    ascender="k",
    descender="cork",
    hero="Put a cork in it: stop for now, keep the bottle. The mark is the feed's endless scroll, interrupted: one line, and the ember dot standing in it, holding it still for as long as you choose.",
    hero_alt="cork app icon: an ink vertical line interrupted by an ember dot, on a stone tile",
    hero_shadow="rgba(40,39,38,.28)",
    clear_gradient=("#878580", "#AF3029", "#575653"),
    appear_lead="One mark, four renderings. Light is the default: an ink line on stone with a bare ember dot. Dark turns the tile to night and the line to light stone, a step lighter than kento's, with the bright ember dot; the geometry never changes. Tinted is drawn by the system from luminance, so the dot stays the brightest element; pick a tint to see it. Clear sits on the wallpaper as glass.",
    light_caption="stone tile · ink glyph",
    dark_caption="night tile · light-stone glyph",
    sizes_lead="One line, one clearing, one dot. The 56-unit gap stays open down to 16 px, and the dot holds the line apart at every size. Sizes in points, from App Store down to the menu bar.",
    construction=CONSTRUCTION,
    rules=RULES,
    palette_lead="Taken from kafkade's Flexoki colours. Stone (Flexoki base-300) belongs to cork, the family's light neutral, beside kento's sumi, the dark one; signal yellow is brega's, deep teal toku's, deep olive fond's, navy ldgr's, blue rook's, and ember is kafkade's. Ink on stone reads at 7.3 : 1 and ember at 3.1 : 1, so the dot sits bare. The dark glyph is base-200, a step lighter than kento's, so the two stay apart in dark mode.",
))
