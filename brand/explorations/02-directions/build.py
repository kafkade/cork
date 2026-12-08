#!/usr/bin/env python3
"""cork, round 2: fourteen directions and the contact sheet. No dependencies.

    python3 brand/explorations/02-directions/build.py

Writes NN-name.svg (paper glyph on graphite, the neutral shape tile) and preview.html
next to this file. The preview recolours every concept through CSS variables, shows each
one beside the siblings and on a home screen, and lets you shortlist directions.

Like round 1, this round moves to kafkade/brand (explorations/cork/02-directions/) when
the maintainer archives it. Sibling icons and fonts come from a kafkade/brand checkout
next to this repository, or from the brand repo itself once archived.
"""
import math
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find_brand():
    for base in HERE.parents:
        if (base / "assets" / "apps").is_dir() and (base / "fonts" / "fonts.css").is_file():
            return base
        sibling = base.parent / "brand"
        if (sibling / "assets" / "apps").is_dir():
            return sibling
    raise SystemExit("kafkade/brand checkout not found next to this repository")


BRAND = Path(os.path.relpath(find_brand(), HERE)).as_posix()

PAPER, INK, EMBER, EMBER_DARK, NIGHT = "#FFFCF0", "#282726", "#AF3029", "#D14D41", "#1C1B1A"
TILE_COLOUR = "#403E3C"  # graphite: shapes are judged on a neutral first

SW = 96      # family stroke
DOT = 102    # family dot radius (100–104)
SEAT = 150   # paper seat round the dot where ember is under 2.5 : 1 on the tile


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


# Role tokens, resolved per output: @g glyph, @d dot seat, @r inset ring, @e ember,
# @t tile (cut-outs).
def stroke(d, w=SW, cap="round"):
    return (f'<path d="{d}" fill="none" stroke="@g" stroke-width="{w}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round"/>')


def solid(d):
    return f'<path d="{d}" fill="@g"/>'


def disc(cx, cy, r, role="@g"):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{role}"/>'


def dot(cx, cy, seat=SEAT, r=DOT):
    """The ember dot on a paper seat; the seat goes away where bare ember is allowed."""
    return disc(cx, cy, seat, "@d") + disc(cx, cy, r, "@e")


def inset(cx, cy, ring, r=DOT):
    """The ember dot set into a solid glyph through a cut-out ring, in every appearance."""
    return disc(cx, cy, ring, "@r") + disc(cx, cy, r, "@e")


def gap(cx, cy, r):
    """A cut-out in the tile colour, so a stroke passes behind the dot."""
    return disc(cx, cy, r, "@t")


def at(dx, dy, *parts, rotate=0):
    rot = f" rotate({rotate:g} 512 512)" if rotate else ""
    return f'<g transform="translate({dx:g} {dy:g}){rot}">' + "".join(parts) + "</g>"


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1)


def arc(cx, cy, r, start, end):
    """Clockwise arc (SVG y-down) from start to end degrees."""
    (x0, y0), (x1, y1) = polar(cx, cy, r, start), polar(cx, cy, r, end)
    large = 1 if (end - start) % 360 > 180 else 0
    return f"M{x0:g},{y0:g} A{r},{r} 0 {large} 1 {x1:g},{y1:g}"


def rrect(x, y, w, h, r):
    return (f"M{x + r:g},{y:g} H{x + w - r:g} A{r},{r} 0 0 1 {x + w:g},{y + r:g} "
            f"V{y + h - r:g} A{r},{r} 0 0 1 {x + w - r:g},{y + h:g} H{x + r:g} "
            f"A{r},{r} 0 0 1 {x:g},{y + h - r:g} V{y + r:g} A{r},{r} 0 0 1 {x + r:g},{y:g} Z")


def taper(top, bottom, y0, y1, r):
    """A stopper's shank: a slightly tapered block with rounded corners."""
    tl, tr, bl, br = 512 - top / 2, 512 + top / 2, 512 - bottom / 2, 512 + bottom / 2
    return (f"M{tl + r:g},{y0} H{tr - r:g} Q{tr:g},{y0} {tr:g},{y0 + r} "
            f"L{br:g},{y1 - r} Q{br:g},{y1} {br - r:g},{y1} H{bl + r:g} "
            f"Q{bl:g},{y1} {bl:g},{y1 - r} L{tl:g},{y0 + r} Q{tl:g},{y0} {tl + r:g},{y0} Z")


# Geometry that several concepts share.
_t0 = polar(512, 532, 262, -90)   # timer: starts at the dot (top) …
_t1 = polar(512, 532, 262, 180)   # … and runs clockwise three quarters round
_c1 = polar(538, 512, 252, 48)    # c: open on the right, round cap below …
_c0 = polar(538, 512, 252, -52)   # … ball terminal above, which is the dot
_l0, _l1 = polar(700, 512, 380, 146), polar(700, 512, 380, 214)  # ( left bracket
_r0, _r1 = polar(324, 512, 380, -34), polar(324, 512, 380, 34)   # ) right bracket

# (slug, family, idea, risk, svg)
CONCEPTS = [
    ("cork", "the object",
     "A wine cork, tipped as if just pulled, with the dot as its wine-stained end. "
     "The most literal: the name, drawn.",
     "Upright it reads as an old phone with a home button; tipped, as a pill or a "
     "battery. Ownable only if the stain sells it.",
     at(0, 0, solid(rrect(342, 214, 340, 596, 84)), inset(512, 660, 128), rotate=-24)),
    ("stopper", "the object",
     "A bar-top stopper, the cork a bottle of spirits keeps: a cap you grip and a "
     "shank that seals. The dot is the seal.",
     "A mushroom, a nail, or a push pin; the cap must stay wide and flat.",
     solid(rrect(272, 236, 480, 150, 64)) + solid(taper(270, 236, 376, 788, 60))
     + inset(512, 664, 124)),
    ("comma", "punctuation",
     "A comma whose head is the dot: a pause, not a full stop. You'll get back to it.",
     "One ball and a tail sits close to kento's quotation mark, and reads as an "
     "apostrophe on its own.",
     at(-20, -40, stroke("M590,500 C600,600 560,690 440,760"), dot(512, 430))),
    ("semicolon", "punctuation",
     "The dot over a comma: the sentence pauses, then carries on. Focus first, the "
     "rest after.",
     "A winking face ;) and a coder's mark; two parts at 16 px.",
     at(-12, -20, dot(512, 300), disc(512, 612, 104),
        stroke("M566,640 C574,712 548,770 466,820"))),
    ("colon", "punctuation",
     "Two dots, the lower one ember: the pause before what follows. 'cork: later.'",
     "Two balls stacked sit close to rook's repeat sign and read as a ratio.",
     disc(512, 328, 136) + dot(512, 696, seat=136)),
    ("fermata", "notation",
     "The hold sign from music: an arc over the dot. The note is held, on purpose, "
     "as long as you choose.",
     "An eye, a face, or a sunrise; the arc must stay a flat, wide half.",
     at(0, 36, stroke("M232,610 C232,330 792,330 792,610"), dot(512, 600))),
    ("aside", "punctuation",
     "The dot set apart in brackets: an aside, a quiet room inside the sentence.",
     "An eye, a radio button, or a lens.",
     stroke(f"M{_l0[0]:g},{_l0[1]:g} A380,380 0 0 1 {_l1[0]:g},{_l1[1]:g}")
     + stroke(f"M{_r0[0]:g},{_r0[1]:g} A380,380 0 0 1 {_r1[0]:g},{_r1[1]:g}")
     + dot(512, 512)),
    ("interrupted", "mechanism",
     "The swipe, interrupted: a thumb's stroke up the screen, with the dot standing "
     "in its way.",
     "A 'no' sign, ø, or a slashed circle.",
     stroke("M256,768 L768,256") + gap(512, 512, 206) + dot(512, 512)),
    ("rest", "notation",
     "The eighth rest from music, the notation for a short silence: the dot is its "
     "flag, and the stem carries the pause down the bar.",
     "A 7 or a 4 with a ball; a hook or a cane.",
     at(-10, 0, stroke("M440,444 C530,474 608,438 650,318 L478,800"), dot(400, 350, seat=128))),
    ("timer", "mechanism",
     "A focus session: time runs three quarters of the way round from the dot, and "
     "stops where you choose.",
     "A loading spinner or a refresh arrow.",
     stroke(f"M{_t0[0]:g},{_t0[1]:g} A262,262 0 1 1 {_t1[0]:g},{_t1[1]:g}")
     + dot(*_t0, seat=136)),
    ("dial", "mechanism",
     "A kitchen timer's knob, the dot its pointer, wound to a stretch of focus. "
     "Pomodoro without the tomato.",
     "An eye, a lens, or a record button.",
     stroke("M512,232 A280,280 0 1 1 511.9,232") + dot(*polar(512, 512, 120, -40), seat=128)),
    ("c-terminal", "letter c",
     "A lowercase c with a ball terminal, the dot, as a typeface would draw it.",
     "A letter only (rook's round 1: letters read as other letters); a C-clamp.",
     at(-26, 0, stroke(f"M{_c0[0]:g},{_c0[1]:g} A252,252 0 1 0 {_c1[0]:g},{_c1[1]:g}"),
        dot(*_c0, seat=128))),
    ("threshold", "mechanism",
     "A doorway, and the dot waiting at its foot: a pause on the threshold before "
     "you go in.",
     "A mouse hole, a tombstone, or a person in a door.",
     stroke("M302,812 V480 A210,210 0 0 1 722,480 V812") + dot(512, 690, seat=130)),
    ("float", "the object",
     "Cork floats: the dot riding on calm water, held up rather than held back.",
     "A slider control at 16 px if the water is straight; a bead on a wire.",
     at(0, 20, stroke("M212,612 C312,552 412,552 512,612 C612,672 712,672 812,612"),
        gap(512, 470, 190), dot(512, 470))),
]


def resolve_file(body):
    return (body.replace('stroke="@g"', f'stroke="{PAPER}"').replace('fill="@g"', f'fill="{PAPER}"')
            .replace('fill="@d"', f'fill="{PAPER}"').replace('fill="@r"', f'fill="{PAPER}"')
            .replace('fill="@e"', f'fill="{EMBER}"').replace('fill="@t"', f'fill="{TILE_COLOUR}"'))


def resolve_css(body):
    return (body.replace('stroke="@g"', 'class="sg"').replace('fill="@g"', 'class="fg"')
            .replace('fill="@d"', 'class="fd"').replace('fill="@r"', 'class="fr"')
            .replace('fill="@e"', 'class="fe"')
            .replace('fill="@t"', 'class="ft"'))


def write_svgs():
    for old in HERE.glob("[0-9][0-9]-*.svg"):
        old.unlink()
    for i, (slug, _family, _idea, _risk, body) in enumerate(CONCEPTS, 1):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
               f'<path d="{TILE}" fill="{TILE_COLOUR}"/>{resolve_file(body)}</svg>\n')
        (HERE / f"{i:02d}-{slug}.svg").write_text(svg, encoding="utf-8")


# name, tile, glyph, seat, dark glyph on night, note. Measured with kafkade/brand
# tools/contrast.py on 2026-12-07: paper on the dark tiles 7.6–11.2 : 1; ink on the light
# tiles 8.1–9.4 : 1, where bare ember is 3.5–4.0 : 1, so the seat is dropped
# (bare ember) and an inset dot's ring takes the tile colour;
# dark glyphs on night 6.4–9.9 : 1.
COLOURS = [
    ("graphite", "#403E3C", PAPER, PAPER, "#B7B5AC", "neutral, for shape only"),
    ("purple", "#5E409D", PAPER, PAPER, "#A699D0", "registry candidate; clearest hue gap from ember"),
    ("deep purple", "#4F3685", PAPER, PAPER, "#A699D0", "deeper; watch ldgr's navy"),
    ("plum", "#641F46", PAPER, PAPER, "#E47DA8", "magenta-800; near kento in lightness"),
    ("cork brown", "#71320D", PAPER, PAPER, "#EC8B49", "orange-800; close in hue to ember"),
    ("bronze", "#503D02", PAPER, PAPER, "#DFB431", "yellow-850; cork-bark brown"),
    ("pine", "#164F4A", PAPER, PAPER, "#5ABDAC", "cyan-800; watch toku's teal"),
    ("cork", "#FCC192", INK, "transparent", "#FCC192", "orange-150; the colour of cork, ink glyph, bare ember 4.0 : 1"),
    ("lavender", "#C4B9E0", INK, "transparent", "#C4B9E0", "purple-200; ink glyph, bare ember 3.5 : 1"),
    ("mint", "#87D3C3", INK, "transparent", "#87D3C3", "cyan-200; ink glyph, bare ember 3.7 : 1"),
]
SIBLINGS = ["brega", "toku", "fond", "ldgr", "rook", "kento"]


def preview():
    symbols = "".join(
        f'<symbol id="c{i:02d}" viewBox="0 0 1024 1024"><path class="ft" d="{TILE}"/>'
        f"{resolve_css(body)}</symbol>"
        for i, (*_, body) in enumerate(CONCEPTS, 1))

    def use(i, px, cls="icon"):
        return (f'<svg class="{cls}" width="{px}" height="{px}" aria-hidden="true">'
                f'<use href="#c{i:02d}"/></svg>')

    swatches = "".join(
        f'<label class="swatch"><input type="radio" name="colour" value="{tile}" '
        f'data-glyph="{glyph}" data-seat="{seat}" data-ring="{tile if glyph == INK else PAPER}" data-night="{light}" data-name="{name}" '
        f'data-note="{note}"{" checked" if n == 0 else ""}>'
        f'<span class="chip" style="background:{tile}"></span>{name}</label>'
        for n, (name, tile, glyph, seat, light, note) in enumerate(COLOURS))

    sib_img = {s: f'<img src="{BRAND}/assets/apps/{s}-icon-light.svg" width="60" height="60" alt="{s}">'
               for s in SIBLINGS}
    sibs = "".join(sib_img.values())
    items = []
    for i, (slug, family, idea, risk, _body) in enumerate(CONCEPTS, 1):
        items.append(
            f'<li class="concept" id="{i:02d}-{slug}" data-id="{i:02d}" data-slug="{slug}">'
            f'<button class="hero" type="button" data-home="{i:02d}" '
            f'aria-label="Show {slug} on the home screen">{use(i, 180)}</button>'
            f'<div class="text"><h2><span class="num">{i:02d}</span>{slug}</h2>'
            f'<p class="family">{family}</p><p class="idea">{idea}</p>'
            f'<p class="risk"><span>Risk</span>{risk}</p>'
            f'<label class="pick"><input type="checkbox" value="{i:02d}"> Shortlist</label></div>'
            f'<div class="sizes" aria-label="{slug} at 60, 29 and 16 px">'
            f'<figure>{use(i, 60)}<figcaption>60</figcaption></figure>'
            f'<figure>{use(i, 29)}<figcaption>29</figcaption></figure>'
            f'<figure>{use(i, 16)}<figcaption>16</figcaption></figure></div>'
            f'<div class="family-row" aria-label="{slug} beside the siblings">{sibs}{use(i, 60)}</div>'
            "</li>")

    overview = "".join(
        f'<a class="ov-cell" href="#{i:02d}-{slug}" title="{i:02d} {slug}">{use(i, 60)}'
        f'<span class="ov-small">{use(i, 29)}{use(i, 16)}</span>'
        f'<span class="ov-label">{i:02d}</span></a>'
        for i, (slug, *_r) in enumerate(CONCEPTS, 1))

    home_apps = [("Calendar", None), ("Photos", None), ("brega", "brega"), ("Maps", None),
                 ("toku", "toku"), ("Notes", None), ("fond", "fond"), ("Weather", None),
                 ("ldgr", "ldgr"), ("Music", None), ("rook", "rook"), ("cork", "cork"),
                 ("kento", "kento"), ("Clock", None), ("Settings", None), ("Mail", None)]
    cells = []
    for label, app in home_apps:
        if app == "cork":
            icon = '<svg class="icon home-cork" width="60" height="60" aria-hidden="true"><use href="#c01"/></svg>'
        elif app:
            icon = (f'<img class="sib-light" src="{BRAND}/assets/apps/{app}-icon-light.svg" width="60" height="60" alt="">')
        else:
            icon = '<span class="blank" aria-hidden="true"></span>'
        cells.append(f'<div class="app"><div class="app-icon">{icon}</div><span>{label}</span></div>')

    page = (TEMPLATE.replace("{{OVERVIEW}}", overview).replace("{{SYMBOLS}}", symbols)
            .replace("{{SWATCHES}}", swatches).replace("{{ITEMS}}", "\n".join(items))
            .replace("{{HOME}}", "".join(cells)).replace("{{COUNT}}", str(len(CONCEPTS)))
            .replace("{{BRAND}}", BRAND).replace("{{PAPER}}", PAPER).replace("{{EMBER}}", EMBER)
            .replace("{{EMBER_DARK}}", EMBER_DARK).replace("{{NIGHT}}", NIGHT))
    (HERE / "preview.html").write_text(page, encoding="utf-8")


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>cork, round 2: directions</title>
<link rel="stylesheet" href="{{BRAND}}/fonts/fonts.css">
<style>
:root {
  --paper: {{PAPER}}; --paper-2: #F2F0E5; --paper-3: #E6E4D9; --hair: #DAD8CE; --muted: #6F6E69;
  --ink: #1C1B1A; --ink-2: #403E3C; --ember: {{EMBER}};
  --colour: #403E3C; --night-glyph: #B7B5AC; --tile-glyph: var(--paper);
  --tile-seat: var(--paper); --tile-ring: var(--paper);
  --tile: var(--colour); --glyph: var(--tile-glyph); --seat: var(--tile-seat); --ring: var(--tile-ring);
  --dot: var(--ember);
  --ease: cubic-bezier(.16,1,.3,1);
  --wall: linear-gradient(160deg, #DAD8CE 0%, #CECDC3 55%, #B7B5AC 100%);
}
:root[data-appearance="dark"] {
  --tile: {{NIGHT}}; --glyph: var(--night-glyph); --seat: transparent; --ring: {{NIGHT}};
  --dot: {{EMBER_DARK}};
  --wall: linear-gradient(160deg, #343331 0%, #1C1B1A 60%, #100F0F 100%);
}
* { box-sizing: border-box; }
html { background: var(--paper); color: var(--ink); scroll-padding-top: var(--head, 0px); }
body { margin: 0; font: 400 16px/1.55 "IBM Plex Sans", system-ui, sans-serif; }
::selection { background: var(--ember); color: var(--paper); }
:focus-visible { outline: 2px solid var(--ember); outline-offset: 3px; }
code { font: 400 0.9em "IBM Plex Mono", monospace; }
.ft { fill: var(--tile); }
.fg { fill: var(--glyph); }
.sg { stroke: var(--glyph); }
.fd { fill: var(--seat); }
.fr { fill: var(--ring); }
.fe { fill: var(--dot); }
.icon { display: block; }
.icon * { transition: fill .35s var(--ease), stroke .35s var(--ease); }

.masthead {
  position: sticky; top: 0; z-index: 3; border-bottom: 1px solid var(--hair);
  background: color-mix(in srgb, var(--paper) 92%, transparent); backdrop-filter: blur(10px);
}
.masthead-inner {
  max-width: 1240px; margin: 0 auto; padding: 22px 32px 18px;
  display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 560px); gap: 10px 48px; align-items: end;
}
h1 {
  font: 600 clamp(30px, 4vw, 46px)/1 "Space Grotesk", sans-serif; letter-spacing: -0.02em;
  margin: 0; display: flex; align-items: baseline; gap: 0.3em;
}
h1 .mark { width: 0.34em; height: 0.34em; border-radius: 50%; background: var(--ember); display: inline-block; margin-left: -0.18em; }
h1 small { font: 500 13px/1 "IBM Plex Mono", monospace; color: var(--muted); letter-spacing: 0; margin-left: 0.4em; }
.lede { grid-column: 1; margin: 0; max-width: 66ch; color: var(--ink-2); font-size: 15px; text-wrap: pretty; }
.controls { grid-row: 1 / span 2; grid-column: 2; display: grid; gap: 8px; justify-items: end; }
fieldset { border: 0; margin: 0; padding: 0; display: flex; gap: 6px; flex-wrap: wrap; justify-content: end; }
legend { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.swatch, .mode, .pick {
  position: relative; display: inline-flex; gap: 8px; align-items: center;
  padding: 6px 12px 6px 7px; border: 1px solid var(--hair); border-radius: 999px;
  cursor: pointer; font-size: 13px; line-height: 1.2; background: var(--paper);
  transition: border-color .2s var(--ease), background-color .2s var(--ease), color .2s var(--ease);
}
.mode { padding: 6px 14px; }
.swatch:hover, .mode:hover, .pick:hover { border-color: var(--muted); }
.swatch input, .mode input, .pick input { position: absolute; opacity: 0; inset: 0; margin: 0; cursor: pointer; }
.swatch:has(input:checked), .mode:has(input:checked) { border-color: var(--ink); background: var(--paper-2); }
.swatch:has(input:focus-visible), .mode:has(input:focus-visible), .pick:has(input:focus-visible) { outline: 2px solid var(--ember); outline-offset: 2px; }
.chip { width: 16px; height: 16px; border-radius: 5px; box-shadow: inset 0 0 0 1px rgb(28 27 26 / .12); }
.now { font: 400 12px/1.4 "IBM Plex Mono", monospace; color: var(--muted); margin: 2px 0 0; text-align: right; }

.tray {
  grid-column: 1 / -1; display: flex; gap: 12px; align-items: center; flex-wrap: wrap;
  font-size: 14px; color: var(--ink-2); min-height: 32px;
}
.tray strong { font: 500 12px/1 "IBM Plex Mono", monospace; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
.tray .chosen { display: flex; gap: 8px; flex-wrap: wrap; }
.tray .chosen a { display: inline-flex; gap: 6px; align-items: center; color: var(--ink); text-decoration: none; padding: 3px 10px 3px 4px; border-radius: 999px; background: var(--paper-2); }
.tray .chosen a:hover { background: var(--paper-3); }
.tray .empty { color: var(--muted); }
.tray button {
  font: 500 13px/1 "IBM Plex Sans", sans-serif; padding: 8px 14px; border-radius: 999px; cursor: pointer;
  border: 1px solid var(--ink); background: var(--ink); color: var(--paper);
  transition: background-color .2s var(--ease), color .2s var(--ease);
}
.tray button:hover { background: var(--ink-2); }
.tray button:disabled { opacity: .35; cursor: default; }

main { max-width: 1240px; margin: 0 auto; padding: 0 32px 96px; }
.lead {
  display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 40px; align-items: start;
  padding: 32px 0 36px; border-bottom: 1px solid var(--hair);
}
.overview { display: grid; grid-template-columns: repeat(auto-fill, minmax(84px, 1fr)); gap: 22px 10px; }
.ov-cell {
  display: grid; justify-items: center; gap: 8px; padding: 10px 0 8px; border-radius: 14px;
  color: var(--muted); text-decoration: none; transition: background-color .2s var(--ease);
}
.ov-cell:hover { background: var(--paper-2); }
.ov-small { display: flex; gap: 8px; align-items: center; }
.ov-label { font: 400 11px/1 "IBM Plex Mono", monospace; }
.lead-note { margin: 18px 0 0; color: var(--muted); font-size: 14px; max-width: 64ch; }

.phone {
  position: sticky; top: calc(var(--head, 0px) + 16px);
  width: 300px; border-radius: 46px; padding: 12px; background: #100F0F;
  box-shadow: 0 24px 48px -20px rgb(28 27 26 / .45), 0 2px 6px rgb(28 27 26 / .2);
}
.screen {
  border-radius: 36px; background: var(--wall); padding: 46px 16px 20px;
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px 8px;
  transition: background .35s var(--ease);
}
.app { display: grid; justify-items: center; gap: 5px; }
.app-icon { width: 52px; height: 52px; }
.app-icon .icon, .app-icon img { width: 52px; height: 52px; }
.app-icon .blank { display: block; width: 52px; height: 52px; border-radius: 23%; background: rgb(255 252 240 / .4); }
:root[data-appearance="dark"] .app-icon .blank { background: rgb(255 252 240 / .1); }
:root[data-appearance="dark"] .sib-light { filter: saturate(.7) brightness(.8); }
.app span {
  font: 500 10.5px/1.2 -apple-system, "SF Pro Text", "IBM Plex Sans", sans-serif; color: var(--ink);
  max-width: 64px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
:root[data-appearance="dark"] .app span { color: #F2F0E5; }
.phone-caption { margin: 12px 0 0; text-align: center; font: 400 12px/1.4 "IBM Plex Mono", monospace; color: var(--muted); }

.concepts { list-style: none; margin: 0; padding: 0; }
.concept {
  display: grid; grid-template-columns: 180px minmax(0, 1fr) auto; gap: 20px 40px;
  padding: 40px 0 36px; border-bottom: 1px solid var(--hair); align-items: start;
  scroll-margin-top: calc(var(--head, 0px) + 12px);
  transition: background-color .3s var(--ease);
}
.concept.is-picked { background: linear-gradient(90deg, color-mix(in srgb, var(--ember) 6%, transparent), transparent 60%); }
.hero { grid-row: span 2; padding: 0; border: 0; background: none; cursor: pointer; border-radius: 40px; }
.hero .icon { filter: drop-shadow(0 10px 18px rgb(28 27 26 / 0.16)); transition: transform .3s var(--ease); }
.hero:hover .icon { transform: translateY(-3px); }
.text h2 { font: 600 28px/1.05 "Space Grotesk", sans-serif; letter-spacing: -0.02em; margin: 4px 0 6px; }
.num { font: 500 13px/1 "IBM Plex Mono", monospace; color: var(--muted); letter-spacing: 0; margin-right: 10px; vertical-align: 0.4em; }
.family { margin: 0 0 14px; font: 500 12px/1 "IBM Plex Mono", monospace; color: var(--muted); }
.idea { margin: 0 0 8px; max-width: 56ch; text-wrap: pretty; }
.risk { margin: 0 0 16px; max-width: 56ch; color: var(--ink-2); font-size: 14px; }
.risk span { font: 500 11px/1 "IBM Plex Mono", monospace; text-transform: uppercase; letter-spacing: .06em; color: var(--ember); margin-right: 8px; }
.pick { padding: 6px 14px 6px 30px; }
.pick::before {
  content: ""; position: absolute; left: 10px; width: 12px; height: 12px; border-radius: 50%;
  border: 1.5px solid var(--muted); transition: background-color .2s var(--ease), border-color .2s var(--ease);
}
.pick:has(input:checked) { border-color: var(--ember); color: var(--ember); }
.pick:has(input:checked)::before { background: var(--ember); border-color: var(--ember); }
.sizes { display: flex; gap: 22px; align-items: end; padding-top: 6px; }
figure { margin: 0; display: grid; justify-items: center; gap: 6px; }
figcaption { font: 400 11px/1 "IBM Plex Mono", monospace; color: var(--muted); }
.family-row {
  grid-column: 2 / span 2; display: flex; gap: 14px; align-items: center; padding: 14px 16px;
  background: var(--paper-2); border-radius: 14px; width: max-content; max-width: 100%;
}
.family-row img { display: block; }
.foot { margin-top: 40px; color: var(--muted); font-size: 14px; max-width: 72ch; }

@media (max-width: 1100px) {
  .masthead { position: static; }
  .phone { position: static; }
  .masthead-inner { grid-template-columns: 1fr; }
  .controls { grid-row: auto; grid-column: 1; justify-items: start; }
  fieldset { justify-content: start; }
  .now { text-align: left; }
}
@media (max-width: 980px) {
  .lead { grid-template-columns: 1fr; }
  .phone { justify-self: center; }
}
@media (max-width: 860px) {
  .masthead-inner { padding: 20px; }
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
  <h1><span>cork</span><span class="mark" aria-hidden="true"></span><small>round 2 · {{COUNT}} directions</small></h1>
  <p class="lede">Put a cork in it: stop for now, keep the bottle. Each direction is exact SVG on
  the 1024 grid with the 96-unit stroke and one ember dot doing a job: the stain on the cork, the
  head of a comma, the note held under a fermata. Shapes are drawn on graphite; try a tile or the
  dark appearance, click an icon to put it on the home screen, and shortlist the ones worth
  refining.</p>
  <div class="controls">
    <fieldset><legend>Tile colour</legend>{{SWATCHES}}</fieldset>
    <fieldset><legend>Appearance</legend>
      <label class="mode"><input type="radio" name="appearance" value="light" checked>Light</label>
      <label class="mode"><input type="radio" name="appearance" value="dark">Dark</label>
    </fieldset>
    <p class="now" aria-live="polite"></p>
  </div>
  <div class="tray" aria-live="polite">
    <strong>Shortlist</strong><span class="chosen"></span>
    <button type="button" class="copy" disabled>Copy shortlist</button>
  </div>
</div></header>
<main>
<section class="lead">
  <div>
    <div class="overview" aria-label="All directions at 60, 29 and 16 px">{{OVERVIEW}}</div>
    <p class="lead-note">Every direction at home-screen, settings, and notification sizes. A
    mark has to read at 16 px and not look like another common icon there.</p>
  </div>
  <figure class="phone-wrap">
    <div class="phone"><div class="screen">{{HOME}}</div></div>
    <figcaption class="phone-caption">on the home screen: <span class="home-name">01 cork</span></figcaption>
  </figure>
</section>
<ol class="concepts">
{{ITEMS}}
</ol>
<p class="foot">Generated by <code>build.py</code> in this folder. The SVG files are the graphite
drawings; this page recolours the same shapes. Siblings are shown in their light appearance; on
the home screen they are dimmed in dark mode only to approximate their dark icons.</p>
</main>
<script>
const root = document.documentElement, now = document.querySelector(".now");
const q = new URLSearchParams(location.search);

function apply() {
  const input = document.querySelector('input[name="colour"]:checked'), c = input.dataset;
  const dark = document.querySelector('input[name="appearance"]:checked').value === "dark";
  root.style.setProperty("--colour", input.value);
  root.style.setProperty("--night-glyph", c.night);
  root.style.setProperty("--tile-glyph", c.glyph);
  root.style.setProperty("--tile-seat", c.seat);
  root.style.setProperty("--tile-ring", c.ring);
  root.dataset.appearance = dark ? "dark" : "light";
  now.textContent = dark ? `dark: ${c.night} on night, bright ember` : `${c.name} ${input.value}: ${c.note}`;
}
document.querySelectorAll('input[name="colour"], input[name="appearance"]').forEach((i) => i.addEventListener("change", apply));
const pick = (name, value) => {
  for (const el of document.querySelectorAll(`input[name="${name}"]`)) if (el.value === value) el.checked = true;
};
pick("colour", "#" + (q.get("colour") || "").replace(/^#/, "").toUpperCase());
pick("appearance", (q.get("mode") || "").toLowerCase());

// Click a direction to see it among the siblings on a home screen.
const homeUse = document.querySelector(".home-cork use"), homeName = document.querySelector(".home-name");
function showHome(id) {
  const li = document.querySelector(`.concept[data-id="${id}"]`);
  if (!li) return;
  homeUse.setAttribute("href", `#c${id}`);
  homeName.textContent = `${id} ${li.dataset.slug}`;
}
document.querySelectorAll(".hero").forEach((b) => b.addEventListener("click", () => showHome(b.dataset.home)));

// Shortlist, kept in this browser and shareable as ?pick=03,08.
const KEY = "cork-round-2-shortlist", chosen = document.querySelector(".chosen"), copy = document.querySelector(".copy");
const boxes = [...document.querySelectorAll(".pick input")];
let saved = [];
try { saved = JSON.parse(localStorage.getItem(KEY) || "[]"); } catch { saved = []; }
const fromUrl = (q.get("pick") || "").split(",").map((s) => s.trim().padStart(2, "0")).filter((s) => s !== "00");
for (const b of boxes) b.checked = (fromUrl.length ? fromUrl : saved).includes(b.value);
function renderTray() {
  const picked = boxes.filter((b) => b.checked);
  chosen.replaceChildren();
  for (const b of boxes) b.closest(".concept").classList.toggle("is-picked", b.checked);
  if (!picked.length) {
    const e = document.createElement("span"); e.className = "empty"; e.textContent = "nothing yet";
    chosen.append(e);
  }
  for (const b of picked) {
    const li = b.closest(".concept"), a = document.createElement("a");
    a.href = `#${li.id}`;
    a.innerHTML = `<svg class="icon" width="22" height="22" aria-hidden="true"><use href="#c${b.value}"/></svg>${b.value} ${li.dataset.slug}`;
    chosen.append(a);
  }
  copy.disabled = !picked.length;
  try { localStorage.setItem(KEY, JSON.stringify(picked.map((b) => b.value))); } catch { /* private mode */ }
}
boxes.forEach((b) => b.addEventListener("change", renderTray));
copy.addEventListener("click", async () => {
  const text = boxes.filter((b) => b.checked).map((b) => `${b.value} ${b.closest(".concept").dataset.slug}`).join(", ");
  try { await navigator.clipboard.writeText(text); copy.textContent = "Copied"; }
  catch { copy.textContent = text; }
  setTimeout(() => { copy.textContent = "Copy shortlist"; }, 1600);
});

const head = document.querySelector(".masthead");
const setHead = () => root.style.setProperty(
  "--head", getComputedStyle(head).position === "sticky" ? head.offsetHeight + "px" : "0px");
setHead();
new ResizeObserver(setHead).observe(head);
apply();
renderTray();
if (q.get("home")) showHome(q.get("home").padStart(2, "0"));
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
