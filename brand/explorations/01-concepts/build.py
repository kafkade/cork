#!/usr/bin/env python3
"""cork, round 1: concept SVGs and the contact sheet. No dependencies.

    python3 brand/explorations/01-concepts/build.py

Writes NN-name.svg (paper glyph on graphite, the neutral shape tile) and preview.html
next to this file. The preview recolours every concept through CSS variables, so the
SVG files stay exact drawings and the colour study needs no extra files.

This round lives in the cork repo until the maintainer archives it in kafkade/brand
(explorations/cork/01-concepts/). Sibling icons and fonts are linked from a local
kafkade/brand checkout next to this repo (../brand) or, once archived, from the
brand repo itself.
"""
import math
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find_brand():
    for base in HERE.parents:
        if (base / "assets" / "apps").is_dir() and (base / "fonts" / "fonts.css").is_file():
            return base  # archived inside kafkade/brand
        sibling = base.parent / "brand"
        if (sibling / "assets" / "apps").is_dir():
            return sibling  # cork repo next to a kafkade/brand checkout
    raise SystemExit("kafkade/brand checkout not found next to this repository")


BRAND = Path(os.path.relpath(find_brand(), HERE)).as_posix()

PAPER, INK, EMBER, EMBER_DARK, NIGHT = "#FFFCF0", "#282726", "#AF3029", "#D14D41", "#1C1B1A"
TILE_COLOUR = "#403E3C"  # graphite: lock the shapes on a neutral first (brand playbook, step 4)

SW = 96      # family stroke
DOT = 102    # family dot radius
SEAT = 150   # paper seat: ember is under 2.5 : 1 on every dark candidate tile


def squircle(size=1024, n=5.0, steps=240):
    r = size / 2
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s = math.cos(t), math.sin(t)
        x = r + r * math.copysign(abs(c) ** (2 / n), c)
        y = r + r * math.copysign(abs(s) ** (2 / n), s)
        pts.append(f"{x:.1f},{y:.1f}")
    return "M" + " L".join(pts) + " Z"


TILE = squircle()


# Glyph parts use role tokens (@g glyph, @d seat, @e ember) resolved per output.
def stroke(d, w=SW):
    return (f'<path d="{d}" fill="none" stroke="@g" stroke-width="{w}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def solid(d):
    return f'<path d="{d}" fill="@g"/>'


def ring(cx, cy, r, w=SW):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="none" stroke="@g" stroke-width="{w:g}"/>'


def dot(cx, cy, seat=SEAT, r=DOT):
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="{seat:g}" fill="@d"/>'
            f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="@e"/>')


def at(dx, dy, *parts):
    return f'<g transform="translate({dx:g} {dy:g})">' + "".join(parts) + "</g>"


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1)


def arc(cx, cy, r, start, end, sweep=1):
    (x0, y0), (x1, y1) = polar(cx, cy, r, start), polar(cx, cy, r, end)
    large = 1 if (end - start) % 360 > 180 else 0
    return f"M{x0:g},{y0:g} A{r},{r} 0 {large} {sweep} {x1:g},{y1:g}"


def rounded_trapezoid(top, bottom, y0, y1, r=48):
    """A cork in profile: wider at the top, tapered, softly rounded corners."""
    tl, tr = 512 - top / 2, 512 + top / 2
    bl, br = 512 - bottom / 2, 512 + bottom / 2
    return (f"M{tl + r:g},{y0} H{tr - r:g} Q{tr:g},{y0} {tr - 4:g},{y0 + r:g} "
            f"L{br + 4:g},{y1 - r:g} Q{br:g},{y1} {br - r:g},{y1} H{bl + r:g} "
            f"Q{bl:g},{y1} {bl - 4:g},{y1 - r:g} L{tl + 4:g},{y0 + r:g} Q{tl:g},{y0} {tl + r:g},{y0} Z")


# (slug, family, idea, risk, svg)
CONCEPTS = [
    ("in-the-neck", "object", "A bottle neck; the dot is the cork in it. The urge stays in "
     "the bottle until you choose to open it.",
     "Reads as a figure: a head with two arms. The seat and neck merge into one plug.",
     at(0, -10,
        stroke("M282,800 Q282,690 362,600 V400"), stroke("M742,800 Q742,690 662,600 V400"),
        dot(512, 330))),
    ("stained-end", "object", "A cork in profile with the dot at its wine-stained end, the "
     "end that holds everything back.",
     "A tapered block can read as a bucket, a flowerpot, or a bin.",
     at(0, -36, solid(rounded_trapezoid(440, 330, 200, 690)), dot(512, 700))),
    ("corked-loop", "mechanism", "The endless loop of the feed, with the dot plugging the gap. "
     "The scroll stops there.",
     "A ring with a stone (rook's 'again'), or a power or refresh symbol.",
     at(0, 30, stroke(arc(512, 512, 250, -60, 240)), dot(512, 262))),
    ("c-corked", "letter c", "A lowercase c whose open mouth is closed by the dot.",
     "Pac-Man eating a pellet; the letter itself is weak (rook's round 1 lesson).",
     at(-40, 0, stroke(arc(512, 512, 230, 40, 320)), dot(712, 512))),
    ("cork-top", "object", "A cork seen from above, the dot pressed into its face.",
     "A target or a record button.",
     ring(512, 512, 250) + dot(512, 512)),
    ("lid", "mechanism", "The urge rises and meets the lid: the dot held under a bar.",
     "A lamp, a mushroom, or a pin at 16 px.",
     at(0, -20, stroke("M292,360 H732"), dot(512, 560))),
    ("dot-then-wall", "family syntax", "You, then a pause: the dot, then a bar, read like "
     "brega's dot-then-arrow and ldgr's dot-then-equals.",
     "Reads as '.|', a text cursor, or a toggle; the bar is mute.",
     dot(340, 512) + stroke("M700,300 V724")),
    ("held", "mechanism", "The hold sign from music (𝄐): an arc over the dot. Held, not "
     "thrown away.",
     "A face, an eye, or a sunrise.",
     at(0, 40, stroke(arc(512, 560, 260, 180, 360)), dot(512, 560))),
    ("inset", "object", "A cork outline with the dot inset inside it, like toku's bowl and "
     "fond's pan.",
     "A cup or a bin; three heavy outlines in the family already.",
     at(0, -10, stroke(rounded_trapezoid(420, 300, 250, 790, r=56)), dot(512, 520))),
    ("off", "mechanism", "A switch with the dot at off: corked. The toggl reference, "
     "made literal.",
     "It is the system toggle icon; generic, and hard to own as a mark.",
     stroke("M392,352 H632 A160,160 0 0 1 632,672 H392 A160,160 0 0 1 392,352 Z") + dot(392, 512, seat=112)),
    ("narrows", "mechanism", "Two curves closing in, the dot stuck at the narrowest point: "
     "the passage held.",
     "An hourglass (the generic wait icon) or a figure at 16 px.",
     stroke("M300,252 Q420,512 300,772") + stroke("M724,252 Q604,512 724,772") + dot(512, 512)),
    ("bottle-cork", "object", "The neck with a cork pushed in, the dot at its stained end "
     "inside: the most literal version.",
     "Diagram-like and busy at 16 px; also reads as a figure.",
     at(0, -6, stroke("M282,844 Q282,740 352,660 V460"), stroke("M742,844 Q742,740 672,660 V460"),
        solid(rounded_trapezoid(300, 240, 196, 520, r=36)), dot(512, 560, seat=126))),
]


def resolve_file(body):
    return (body.replace('stroke="@g"', f'stroke="{PAPER}"').replace('fill="@g"', f'fill="{PAPER}"')
            .replace('fill="@d"', f'fill="{PAPER}"').replace('fill="@e"', f'fill="{EMBER}"'))


def resolve_css(body):
    return (body.replace('stroke="@g"', 'class="sg"').replace('fill="@g"', 'class="fg"')
            .replace('fill="@d"', 'class="fd"').replace('fill="@e"', 'class="fe"'))


def write_svgs():
    for old in HERE.glob("[0-9][0-9]-*.svg"):
        old.unlink()
    for i, (slug, _family, _idea, _risk, body) in enumerate(CONCEPTS, 1):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
               f'<path d="{TILE}" fill="{TILE_COLOUR}"/>{resolve_file(body)}</svg>\n')
        (HERE / f"{i:02d}-{slug}.svg").write_text(svg, encoding="utf-8")


# name, tile, glyph, seat, light glyph on night (dark appearance), note.
# Measured with kafkade/brand tools/contrast.py on 2026-12-07: paper on the dark tiles
# is 7.6–11.2 : 1; ink on the light tiles 8.1–8.6 : 1, where bare ember is 3.5–3.7 : 1, so
# the seat takes the tile colour. Dark glyphs on night: 6.4–9.9 : 1.
COLOURS = [
    ("graphite", "#403E3C", PAPER, PAPER, "#B7B5AC", "neutral, for shape only"),
    ("purple", "#5E409D", PAPER, PAPER, "#A699D0", "registry candidate; clearest hue gap from ember"),
    ("deep purple", "#4F3685", PAPER, PAPER, "#A699D0", "deeper; watch ldgr's navy"),
    ("plum", "#641F46", PAPER, PAPER, "#E47DA8", "magenta-800; new, near kento in lightness"),
    ("cork brown", "#71320D", PAPER, PAPER, "#EC8B49", "orange-800; the colour of cork, close in hue to ember"),
    ("bronze", "#503D02", PAPER, PAPER, "#DFB431", "yellow-850; warm cork-bark brown"),
    ("pine", "#164F4A", PAPER, PAPER, "#5ABDAC", "cyan-800; watch toku's teal"),
    ("lavender", "#C4B9E0", INK, "#C4B9E0", "#C4B9E0", "purple-200; a light tile, ink glyph, bare ember"),
    ("mint", "#87D3C3", INK, "#87D3C3", "#87D3C3", "cyan-200; a light tile, ink glyph, bare ember"),
]
SIBLINGS = ["brega", "toku", "fond", "ldgr", "rook", "kento"]


def preview():
    symbols = "".join(
        f'<symbol id="c{i:02d}" viewBox="0 0 1024 1024"><path class="ft" d="{TILE}"/>'
        f"{resolve_css(body)}</symbol>"
        for i, (*_, body) in enumerate(CONCEPTS, 1))

    def use(i, px):
        return (f'<svg class="icon" width="{px}" height="{px}" aria-hidden="true">'
                f'<use href="#c{i:02d}"/></svg>')

    swatches = "".join(
        f'<label class="swatch"><input type="radio" name="colour" value="{tile}" '
        f'data-glyph="{glyph}" data-seat="{seat}" data-night="{light}" data-name="{name}" '
        f'data-note="{note}"{" checked" if n == 0 else ""}>'
        f'<span class="chip" style="background:{tile}"></span>{name}</label>'
        for n, (name, tile, glyph, seat, light, note) in enumerate(COLOURS))

    sibs = "".join(f'<img src="{BRAND}/assets/apps/{s}-icon-light.svg" width="60" height="60" alt="{s}">'
                   for s in SIBLINGS)
    items = []
    for i, (slug, family, idea, risk, _body) in enumerate(CONCEPTS, 1):
        items.append(
            f'<li class="concept" id="{i:02d}-{slug}">'
            f'<div class="hero">{use(i, 180)}</div>'
            f'<div class="text"><h2><span class="num">{i:02d}</span>{slug}</h2>'
            f'<p class="family">{family}</p><p class="idea">{idea}</p>'
            f'<p class="risk"><span>Risk</span>{risk}</p></div>'
            f'<div class="sizes" aria-label="{slug} at 60, 29 and 16 px">'
            f'<figure>{use(i, 60)}<figcaption>60</figcaption></figure>'
            f'<figure>{use(i, 29)}<figcaption>29</figcaption></figure>'
            f'<figure>{use(i, 16)}<figcaption>16</figcaption></figure></div>'
            f'<div class="family-row" aria-label="{slug} beside the siblings">{sibs}{use(i, 60)}</div>'
            "</li>")

    overview = "".join(
        f'<div class="ov-row"><span class="ov-size">{px}</span>'
        + "".join(f'<a href="#{i:02d}-{slug}" title="{i:02d} {slug}">{use(i, px)}</a>'
                  for i, (slug, *_r) in enumerate(CONCEPTS, 1))
        + "</div>"
        for px in (60, 29, 16))
    page = (TEMPLATE.replace("{{OVERVIEW}}", overview).replace("{{SYMBOLS}}", symbols).replace("{{SWATCHES}}", swatches)
            .replace("{{ITEMS}}", "\n".join(items)).replace("{{COUNT}}", str(len(CONCEPTS)))
            .replace("{{BRAND}}", BRAND).replace("{{PAPER}}", PAPER).replace("{{EMBER}}", EMBER)
            .replace("{{EMBER_DARK}}", EMBER_DARK).replace("{{NIGHT}}", NIGHT))
    (HERE / "preview.html").write_text(page, encoding="utf-8")


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>cork, round 1: concepts</title>
<link rel="stylesheet" href="{{BRAND}}/fonts/fonts.css">
<style>
:root {
  --paper: {{PAPER}}; --paper-2: #F2F0E5; --hair: #DAD8CE; --muted: #6F6E69;
  --ink: #1C1B1A; --ink-2: #403E3C; --ember: {{EMBER}};
  --colour: #403E3C; --night-glyph: #B7B5AC; --tile-glyph: var(--paper); --tile-seat: var(--paper);
  --tile: var(--colour); --glyph: var(--tile-glyph); --seat: var(--tile-seat); --dot: var(--ember);
}
:root[data-appearance="dark"] {
  --tile: {{NIGHT}}; --glyph: var(--night-glyph); --seat: {{NIGHT}}; --dot: {{EMBER_DARK}};
}
* { box-sizing: border-box; }
html { background: var(--paper); color: var(--ink); }
body { margin: 0; font: 400 16px/1.55 "IBM Plex Sans", system-ui, sans-serif; }
::selection { background: var(--ember); color: var(--paper); }
:focus-visible { outline: 2px solid var(--ember); outline-offset: 3px; }
code { font: 400 0.9em "IBM Plex Mono", monospace; }
.ft { fill: var(--tile); }
.fg { fill: var(--glyph); }
.sg { stroke: var(--glyph); }
.fd { fill: var(--seat); }
.fe { fill: var(--dot); }
.icon { display: block; }
.icon * { transition: fill .35s cubic-bezier(.16,1,.3,1), stroke .35s cubic-bezier(.16,1,.3,1); }

.masthead {
  position: sticky; top: 0; z-index: 2; border-bottom: 1px solid var(--hair);
  background: color-mix(in srgb, var(--paper) 92%, transparent); backdrop-filter: blur(10px);
}
.masthead-inner {
  max-width: 1180px; margin: 0 auto; padding: 22px 32px 20px;
  display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 520px); gap: 10px 48px; align-items: end;
}
h1 {
  font: 600 clamp(30px, 4vw, 46px)/1 "Space Grotesk", sans-serif; letter-spacing: -0.02em;
  margin: 0; display: flex; align-items: baseline; gap: 0.3em;
}
h1 .mark {
  width: 0.34em; height: 0.34em; border-radius: 50%; background: var(--ember); display: inline-block;
  margin-left: -0.18em;
}
h1 small { font: 500 13px/1 "IBM Plex Mono", monospace; color: var(--muted); letter-spacing: 0; margin-left: 0.4em; }
.lede { grid-column: 1; margin: 0; max-width: 64ch; color: var(--ink-2); font-size: 15px; text-wrap: pretty; }
.controls { grid-row: 1 / span 2; grid-column: 2; display: grid; gap: 8px; justify-items: end; }
fieldset { border: 0; margin: 0; padding: 0; display: flex; gap: 6px; flex-wrap: wrap; justify-content: end; }
legend { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.swatch, .mode {
  position: relative; display: inline-flex; gap: 8px; align-items: center;
  padding: 6px 12px 6px 7px; border: 1px solid var(--hair); border-radius: 999px;
  cursor: pointer; font-size: 13px; line-height: 1.2; background: var(--paper);
  transition: border-color .2s cubic-bezier(.16,1,.3,1), background-color .2s cubic-bezier(.16,1,.3,1);
}
.mode { padding: 6px 14px; }
.swatch:hover, .mode:hover { border-color: var(--muted); }
.swatch input, .mode input { position: absolute; opacity: 0; inset: 0; margin: 0; cursor: pointer; }
.swatch:has(input:checked), .mode:has(input:checked) { border-color: var(--ink); background: var(--paper-2); }
.swatch:has(input:focus-visible), .mode:has(input:focus-visible) { outline: 2px solid var(--ember); outline-offset: 2px; }
.chip { width: 16px; height: 16px; border-radius: 5px; }
.now { font: 400 12px/1.4 "IBM Plex Mono", monospace; color: var(--muted); margin: 2px 0 0; text-align: right; }

main { max-width: 1180px; margin: 0 auto; padding: 0 32px 96px; }
.concepts { list-style: none; margin: 0; padding: 0; }
.concept {
  display: grid; grid-template-columns: 180px minmax(0, 1fr) auto; gap: 20px 40px;
  padding: 40px 0 36px; border-bottom: 1px solid var(--hair); align-items: start;
  scroll-margin-top: calc(var(--head, 0px) + 12px);
}
.hero { grid-row: span 2; }
.hero .icon { filter: drop-shadow(0 10px 18px rgb(28 27 26 / 0.16)); }
.text h2 { font: 600 28px/1.05 "Space Grotesk", sans-serif; letter-spacing: -0.02em; margin: 4px 0 6px; }
.num { font: 500 13px/1 "IBM Plex Mono", monospace; color: var(--muted); letter-spacing: 0; margin-right: 10px; vertical-align: 0.4em; }
.family { margin: 0 0 14px; font: 500 12px/1 "IBM Plex Mono", monospace; color: var(--muted); }
.idea { margin: 0 0 8px; max-width: 54ch; text-wrap: pretty; }
.risk { margin: 0; max-width: 54ch; color: var(--ink-2); font-size: 14px; }
.risk span {
  font: 500 11px/1 "IBM Plex Mono", monospace; text-transform: uppercase; letter-spacing: .06em;
  color: var(--ember); margin-right: 8px;
}
.sizes { display: flex; gap: 22px; align-items: end; padding-top: 6px; }
figure { margin: 0; display: grid; justify-items: center; gap: 6px; }
figcaption { font: 400 11px/1 "IBM Plex Mono", monospace; color: var(--muted); }
.family-row {
  grid-column: 2 / span 2; display: flex; gap: 14px; align-items: center; padding: 14px 16px;
  background: var(--paper-2); border-radius: 14px; width: max-content; max-width: 100%;
}
.family-row img { display: block; }
.overview {
  display: grid; gap: 14px; padding: 32px 0 28px; border-bottom: 1px solid var(--hair);
  grid-template-columns: minmax(0, 1fr); overflow-x: auto;
}
.ov-row { display: grid; grid-template-columns: 28px repeat({{COUNT}}, 60px); gap: 16px; align-items: center; justify-items: center; width: max-content; }
.ov-row a { display: grid; place-items: center; border-radius: 22%; }
.ov-size { justify-self: start; font: 400 11px/1 "IBM Plex Mono", monospace; color: var(--muted); }
.foot { margin-top: 40px; color: var(--muted); font-size: 14px; max-width: 72ch; }

@media (max-width: 1100px) { .masthead { position: static; } }
@media (max-width: 860px) {
  .masthead-inner { grid-template-columns: 1fr; padding: 20px; }
  .controls { grid-row: auto; grid-column: 1; justify-items: start; }
  fieldset { justify-content: start; }
  .now { text-align: left; }
  main { padding: 0 20px 64px; }
  .concept { grid-template-columns: 120px minmax(0, 1fr); gap: 16px 20px; }
  .hero .icon { width: 120px; height: 120px; }
  .sizes, .family-row { grid-column: 1 / -1; }
  .family-row { overflow-x: auto; min-width: 0; width: auto; }
  .text { min-width: 0; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{{SYMBOLS}}</defs></svg>
<header class="masthead"><div class="masthead-inner">
  <h1><span>cork</span><span class="mark" aria-hidden="true"></span><small>round 1 · {{COUNT}} concepts</small></h1>
  <p class="lede">Put a cork in it: stop for now, keep the bottle. Every concept is exact SVG
  on the 1024 grid with the 96-unit stroke and one ember dot that does a job. Shapes are drawn on
  graphite first; try the candidate tiles, including two light ones with an ink glyph, or switch to
  the dark appearance.</p>
  <div class="controls">
    <fieldset><legend>Tile colour</legend>{{SWATCHES}}</fieldset>
    <fieldset><legend>Appearance</legend>
      <label class="mode"><input type="radio" name="appearance" value="light" checked>Light</label>
      <label class="mode"><input type="radio" name="appearance" value="dark">Dark</label>
    </fieldset>
    <p class="now" aria-live="polite"></p>
  </div>
</div></header>
<main>
<section class="overview" aria-label="All concepts at 60, 29 and 16 px">{{OVERVIEW}}</section>
<ol class="concepts">
{{ITEMS}}
</ol>
<p class="foot">Generated by <code>build.py</code> in this folder. The SVG files are the graphite
drawings; this page recolours the same shapes. Siblings are shown in their light appearance.</p>
</main>
<script>
const root = document.documentElement, now = document.querySelector(".now");
function apply() {
  const c = document.querySelector('input[name="colour"]:checked').dataset;
  const value = document.querySelector('input[name="colour"]:checked').value;
  const dark = document.querySelector('input[name="appearance"]:checked').value === "dark";
  root.style.setProperty("--colour", value);
  root.style.setProperty("--night-glyph", c.night);
  root.style.setProperty("--tile-glyph", c.glyph);
  root.style.setProperty("--tile-seat", c.seat);
  root.dataset.appearance = dark ? "dark" : "light";
  now.textContent = dark
    ? `dark: ${c.night} on night, bright ember, no ring`
    : `${c.name} ${value}: ${c.note}`;
}
document.querySelectorAll("input").forEach((i) => i.addEventListener("change", apply));
// ?colour=5E409D&mode=dark selects a swatch and appearance, for sharing a view.
const q = new URLSearchParams(location.search);
const pick = (name, value) => {
  for (const el of document.querySelectorAll(`input[name="${name}"]`)) if (el.value === value) el.checked = true;
};
pick("colour", "#" + (q.get("colour") || "").replace(/^#/, "").toUpperCase());
pick("appearance", (q.get("mode") || "").toLowerCase());
// Overview links land below the sticky header, whatever its height.
const head = document.querySelector(".masthead");
const setHead = () => root.style.setProperty(
  "--head", getComputedStyle(head).position === "sticky" ? head.offsetHeight + "px" : "0px");
setHead();
new ResizeObserver(setHead).observe(head);
apply();
try {
  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
} catch { /* a malformed fragment just doesn't scroll */ }
</script>
</body>
</html>
"""

if __name__ == "__main__":
    write_svgs()
    preview()
