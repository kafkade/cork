#!/usr/bin/env python3
"""cork, round 4: one mark (the interrupted scroll), many tiles. No dependencies.

    python3 brand/explorations/04-colour/build.py

Writes <tile>.svg (light app icon) for every candidate tile and preview.html, which shows
each tile in the light and dark appearances, at 60, 29, and 16 px, beside the siblings,
and on two home screens. Every icon is drawn with its exact colours, so what you see is
what would ship. Moves to kafkade/brand (explorations/cork/04-colour/) when archived.
"""
import html
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find_brand():
    for base in HERE.parents:
        if (base / "assets" / "apps").is_dir() and (base / "tools" / "contrast.py").is_file():
            return base
        sibling = base.parent / "brand"
        if (sibling / "assets" / "apps").is_dir():
            return sibling
    raise SystemExit("kafkade/brand checkout not found next to this repository")


BRAND_DIR = find_brand()
BRAND = Path(os.path.relpath(BRAND_DIR, HERE)).as_posix()
sys.path.insert(0, str(BRAND_DIR / "tools"))
from contrast import ratio  # noqa: E402  (kafkade/brand's measured contrast)

PAPER, INK, EMBER, EMBER_DARK, NIGHT = "#FFFCF0", "#282726", "#AF3029", "#D14D41", "#1C1B1A"
SW, DOT, SEAT = 96, 102, 150
CLEAR = 54  # tile-coloured clearance between the dot (or its seat) and the scroll line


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

# The mark: the feed's vertical scroll, held still by the dot. Round caps keep the
# line within the family's 180–844 glyph area; the dot sits a little below centre.
LINE = "M512,228 V796"
DOT_Y = 560


def icon(tile, glyph, dot_colour, seated):
    """One app icon. seated: ember is under 2.5 : 1 on the tile, so it sits on paper."""
    seat = SEAT if seated else DOT
    parts = [
        f'<path d="{TILE}" fill="{tile}"/>',
        f'<path d="{LINE}" fill="none" stroke="{glyph}" stroke-width="{SW}" stroke-linecap="round"/>',
        f'<circle cx="512" cy="{DOT_Y}" r="{seat + CLEAR}" fill="{tile}"/>',
    ]
    if seated:
        parts.append(f'<circle cx="512" cy="{DOT_Y}" r="{SEAT}" fill="{PAPER}"/>')
    parts.append(f'<circle cx="512" cy="{DOT_Y}" r="{DOT}" fill="{dot_colour}"/>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">' + "".join(parts) + "</svg>"


# slug, name, tile, dark-mode glyph, group, note
TILES = [
    ("graphite", "graphite", "#403E3C", "#B7B5AC", "dark",
     "The maintainer's first choice. A neutral: kento's sumi already holds the family's one "
     "neutral tile, and graphite's dark glyph is kento's too."),
    ("soft-graphite", "soft graphite", "#575653", "#CECDC3", "dark",
     "Base-700, a step lighter; the lightest grey that still carries a paper glyph past 6 : 1."),
    ("bronze", "bronze", "#503D02", "#F6E2A0", "dark",
     "Yellow-850, the hue the rules allow. Dark glyph kept pale to stay clear of brega's yellow."),
    ("stone", "stone", "#B7B5AC", "#B7B5AC", "light-neutral",
     "Base-300, a mid-light grey with an ink line and bare ember. Neutral; its dark glyph equals kento's."),
    ("pebble", "pebble", "#DAD8CE", "#DAD8CE", "light-neutral",
     "Base-150, a light warm grey: graphite inverted. Neutral."),
    ("paper", "paper", "#F2F0E5", "#E6E4D9", "light-neutral",
     "Paper 2, nearly white: the inverse of kento's sumi. Neutral, and common on home screens."),
    ("cork", "cork", "#FCC192", "#FCC192", "light-hue",
     "Orange-150, the colour of cork itself. Warm, but brega's yellow is the nearest sibling."),
    ("peach", "peach", "#FED3AF", "#FED3AF", "light-hue",
     "Orange-100, a paler cork."),
    ("lavender", "lavender", "#C4B9E0", "#C4B9E0", "light-hue",
     "Purple-200: calm, and the clearest hue gap from every sibling."),
    ("lilac", "lilac", "#E2D9E9", "#E2D9E9", "light-hue",
     "Purple-100, a paler lavender that sits close to a neutral."),
    ("mist", "mist", "#BFE8D9", "#BFE8D9", "light-hue",
     "Cyan-100, a pale sea green. toku's teal is the nearest sibling."),
    ("blush", "blush", "#FCCFDA", "#FCCFDA", "light-hue",
     "Magenta-100, a pale rose; warm without being cork."),
]
SIBLINGS = ["brega", "toku", "fond", "ldgr", "rook", "kento"]
GROUPS = {"dark": "Dark tiles, paper line",
          "light-neutral": "Light neutrals, ink line",
          "light-hue": "Light hues, ink line"}


def spec(t):
    slug, name, tile, dark_glyph, group, note = t
    light_glyph = PAPER if group == "dark" else INK
    seated = ratio(EMBER, tile) < 2.5
    return {
        "slug": slug, "name": name, "tile": tile, "group": group, "note": note,
        "light": icon(tile, light_glyph, EMBER, seated),
        "dark": icon(NIGHT, dark_glyph, EMBER_DARK, False),
        "glyph_ratio": ratio(light_glyph, tile), "glyph_name": "paper" if group == "dark" else "ink",
        "ember_ratio": ratio(EMBER, tile), "seated": seated,
        "dark_ratio": ratio(dark_glyph, NIGHT), "dark_glyph": dark_glyph,
    }


def inline(svg, px, cls="ic"):
    """An icon in the page: the tile outline is drawn once (#tile) and referenced, to keep
    the page small; the written .svg files keep the full path."""
    svg = svg.replace(f'<path d="{TILE}" fill=', '<use href="#tile" fill=')
    return svg.replace("<svg ", f'<svg class="{cls}" width="{px}" height="{px}" aria-hidden="true" ', 1)


def build():
    for old in HERE.glob("*.svg"):
        old.unlink()
    specs = [spec(t) for t in TILES]
    for s in specs:
        (HERE / f"{s['slug']}.svg").write_text(s["light"] + "\n", encoding="utf-8")

    sib_light = "".join(f'<img src="{BRAND}/assets/apps/{a}-icon-light.svg" width="40" height="40" alt="{a}">'
                        for a in SIBLINGS)
    sections = []
    for group, title in GROUPS.items():
        cards = []
        for s in (x for x in specs if x["group"] == group):
            dot_note = ("ember on a paper seat" if s["seated"]
                        else f"bare ember {s['ember_ratio']:.1f} : 1")
            cards.append(f"""
<article class="card" id="{s['slug']}" data-slug="{s['slug']}" data-name="{html.escape(s['name'])}">
  <header><h3>{html.escape(s['name'])}</h3><code>{s['tile']}</code></header>
  <div class="pair">
    <button class="big" type="button" data-show="{s['slug']}" aria-label="Show {html.escape(s['name'])} on the home screens">{inline(s['light'], 132)}</button>
    <div class="big dark-cell">{inline(s['dark'], 132)}</div>
  </div>
  <div class="small">{inline(s['light'], 60)}{inline(s['light'], 29)}{inline(s['light'], 16)}
    <span class="sep"></span>{inline(s['dark'], 29)}{inline(s['dark'], 16)}</div>
  <div class="sibs">{sib_light}{inline(s['light'], 40)}</div>
  <p class="note">{html.escape(s['note'])}</p>
  <p class="metrics">{s['glyph_name']} line {s['glyph_ratio']:.1f} : 1 · {dot_note} · dark line <code>{s['dark_glyph']}</code> {s['dark_ratio']:.1f} : 1</p>
  <label class="pick"><input type="checkbox" value="{s['slug']}"> Shortlist</label>
  <template class="tpl-light">{inline(s['light'], 52, 'ic home-ic')}</template>
  <template class="tpl-dark">{inline(s['dark'], 52, 'ic home-ic')}</template>
</article>""")
        sections.append(f'<section class="group"><h2>{title}</h2><div class="cards">{"".join(cards)}</div></section>')

    def phone(appearance):
        apps = [("Calendar", None), ("Photos", None), ("brega", "brega"), ("Maps", None),
                ("toku", "toku"), ("Notes", None), ("fond", "fond"), ("Weather", None),
                ("ldgr", "ldgr"), ("Music", None), ("rook", "rook"), ("cork", "cork"),
                ("kento", "kento"), ("Clock", None), ("Settings", None), ("Mail", None)]
        cells = []
        for label, app in apps:
            if app == "cork":
                ic = f'<span class="slot" data-appearance="{appearance}"></span>'
            elif app:
                ic = f'<img class="sib {appearance}" src="{BRAND}/assets/apps/{app}-icon-light.svg" width="52" height="52" alt="">'
            else:
                ic = '<span class="blank"></span>'
            cells.append(f'<div class="app">{ic}<span>{label}</span></div>')
        return f'<div class="phone {appearance}"><div class="screen">{"".join(cells)}</div></div>'

    page = (TEMPLATE.replace("{{BRAND}}", BRAND).replace("{{SECTIONS}}", "\n".join(sections))
            .replace("{{PHONE_LIGHT}}", phone("light")).replace("{{PHONE_DARK}}", phone("dark"))
            .replace("{{HERO}}", inline(specs[0]["light"], 220, "ic hero-ic"))
            .replace("{{COUNT}}", str(len(specs))).replace("{{TILE}}", TILE))
    (HERE / "preview.html").write_text(page, encoding="utf-8")


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>cork, round 4: colour</title>
<link rel="stylesheet" href="{{BRAND}}/fonts/fonts.css">
<style>
:root {
  --paper: #FFFCF0; --paper-2: #F2F0E5; --paper-3: #E6E4D9; --hair: #DAD8CE; --muted: #6F6E69;
  --ink: #1C1B1A; --ink-2: #403E3C; --ember: #AF3029; --ease: cubic-bezier(.16,1,.3,1);
}
* { box-sizing: border-box; }
html { background: var(--paper); color: var(--ink); }
body { margin: 0; font: 400 16px/1.55 "IBM Plex Sans", system-ui, sans-serif; }
::selection { background: var(--ember); color: var(--paper); }
:focus-visible { outline: 2px solid var(--ember); outline-offset: 3px; }
code { font: 400 0.86em "IBM Plex Mono", monospace; }
.ic { display: block; }

.top {
  max-width: 1240px; margin: 0 auto; padding: 40px 32px 32px;
  display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 24px 56px; align-items: end;
  border-bottom: 1px solid var(--hair);
}
h1 {
  font: 600 clamp(30px, 4vw, 46px)/1 "Space Grotesk", sans-serif; letter-spacing: -0.02em;
  margin: 0 0 14px; display: flex; align-items: baseline; gap: 0.3em;
}
h1 .mark { width: 0.34em; height: 0.34em; border-radius: 50%; background: var(--ember); display: inline-block; margin-left: -0.18em; }
h1 small { font: 500 13px/1 "IBM Plex Mono", monospace; color: var(--muted); letter-spacing: 0; margin-left: 0.4em; }
.lede { margin: 0 0 12px; max-width: 66ch; color: var(--ink-2); font-size: 15px; text-wrap: pretty; }
.rule {
  margin: 0; max-width: 66ch; font-size: 14px; color: var(--ink-2); padding: 12px 16px;
  border: 1px solid color-mix(in srgb, var(--ember) 35%, var(--hair)); border-radius: 12px;
  background: color-mix(in srgb, var(--ember) 5%, var(--paper));
}
.rule strong { color: var(--ember); font-weight: 600; }
.hero-ic { filter: drop-shadow(0 18px 30px rgb(28 27 26 / .22)); }
.tray { grid-column: 1 / -1; display: flex; gap: 12px; align-items: center; flex-wrap: wrap; font-size: 14px; color: var(--ink-2); }
.tray b { font: 500 12px/1 "IBM Plex Mono", monospace; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
.tray .chosen { display: flex; gap: 8px; flex-wrap: wrap; }
.tray .chosen a { color: var(--ink); text-decoration: none; padding: 4px 12px; border-radius: 999px; background: var(--paper-2); }
.tray .chosen a:hover { background: var(--paper-3); }
.tray .empty { color: var(--muted); }
.tray button {
  font: 500 13px/1 "IBM Plex Sans", sans-serif; padding: 8px 14px; border-radius: 999px; cursor: pointer;
  border: 1px solid var(--ink); background: var(--ink); color: var(--paper);
}
.tray button:disabled { opacity: .35; cursor: default; }

main { max-width: 1240px; margin: 0 auto; padding: 0 32px 96px; }
.stage {
  display: grid; grid-template-columns: repeat(2, 300px) minmax(0, 1fr); gap: 32px; align-items: start;
  padding: 36px 0; border-bottom: 1px solid var(--hair);
}
.stage-note { align-self: center; color: var(--ink-2); font-size: 15px; max-width: 44ch; margin: 0; }
.stage-note .now { display: block; margin-top: 10px; font: 500 13px/1.4 "IBM Plex Mono", monospace; color: var(--muted); }
.phone {
  border-radius: 46px; padding: 12px; background: #100F0F;
  box-shadow: 0 24px 48px -20px rgb(28 27 26 / .45), 0 2px 6px rgb(28 27 26 / .2);
}
.screen {
  border-radius: 36px; padding: 46px 16px 20px;
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px 8px;
  background: linear-gradient(160deg, #DAD8CE 0%, #CECDC3 55%, #B7B5AC 100%);
}
.phone.dark .screen { background: linear-gradient(160deg, #343331 0%, #1C1B1A 60%, #100F0F 100%); }
.app { display: grid; justify-items: center; gap: 5px; }
.app img, .app .slot, .app .blank, .app .home-ic { width: 52px; height: 52px; display: block; }
.app .blank { border-radius: 23%; background: rgb(255 252 240 / .4); }
.phone.dark .app .blank { background: rgb(255 252 240 / .1); }
.phone.dark .sib { filter: saturate(.7) brightness(.8); }
.app span {
  font: 500 10.5px/1.2 -apple-system, "SF Pro Text", "IBM Plex Sans", sans-serif; color: var(--ink);
  max-width: 64px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.phone.dark .app span { color: #F2F0E5; }

.group { padding: 40px 0 8px; }
.group h2 { font: 600 24px/1.1 "Space Grotesk", sans-serif; letter-spacing: -0.02em; margin: 0 0 20px; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 20px; }
.card {
  border: 1px solid var(--hair); border-radius: 16px; padding: 18px 18px 16px; background: var(--paper);
  display: grid; gap: 14px; transition: border-color .2s var(--ease), background-color .2s var(--ease);
}
.card.is-picked { border-color: var(--ember); background: color-mix(in srgb, var(--ember) 4%, var(--paper)); }
.card.is-shown { box-shadow: 0 12px 28px -18px rgb(28 27 26 / .45); }
.card header { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
.card h3 { margin: 0; font: 600 21px/1.1 "Space Grotesk", sans-serif; letter-spacing: -0.02em; }
.card header code { color: var(--muted); }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.big { display: grid; place-items: center; padding: 14px; border-radius: 14px; background: var(--paper-2); border: 0; }
button.big { cursor: pointer; transition: background-color .2s var(--ease); }
button.big:hover { background: var(--paper-3); }
.dark-cell { background: #343331; }
.small { display: flex; align-items: end; gap: 12px; }
.small .sep { width: 1px; align-self: stretch; background: var(--hair); margin: 0 4px; }
.sibs { display: flex; gap: 6px; align-items: center; padding: 10px; border-radius: 12px; background: var(--paper-2); overflow-x: auto; }
.sibs img, .sibs .ic { flex: none; }
.note { margin: 0; font-size: 14px; color: var(--ink-2); text-wrap: pretty; }
.metrics { margin: 0; font: 400 12px/1.5 "IBM Plex Mono", monospace; color: var(--muted); }
.pick {
  position: relative; justify-self: start; display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 14px 6px 30px; border: 1px solid var(--hair); border-radius: 999px; font-size: 13px; cursor: pointer;
}
.pick input { position: absolute; opacity: 0; inset: 0; margin: 0; cursor: pointer; }
.pick::before {
  content: ""; position: absolute; left: 10px; width: 12px; height: 12px; border-radius: 50%;
  border: 1.5px solid var(--muted);
}
.pick:has(input:checked) { border-color: var(--ember); color: var(--ember); }
.pick:has(input:checked)::before { background: var(--ember); border-color: var(--ember); }
.pick:has(input:focus-visible) { outline: 2px solid var(--ember); outline-offset: 2px; }
.foot { margin-top: 40px; color: var(--muted); font-size: 14px; max-width: 72ch; }

@media (max-width: 1000px) {
  .top { grid-template-columns: 1fr; }
  .hero-ic { width: 140px; height: 140px; }
  .stage { grid-template-columns: repeat(auto-fit, minmax(280px, 300px)); justify-content: center; }
  .stage-note { grid-column: 1 / -1; max-width: none; }
}
@media (max-width: 640px) {
  .top, main { padding-left: 20px; padding-right: 20px; }
  .cards { grid-template-columns: 1fr; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><path id="tile" d="{{TILE}}"/></defs></svg>
<header class="top">
  <div>
    <h1><span>cork</span><span class="mark" aria-hidden="true"></span><small>round 4 · one mark, {{COUNT}} tiles</small></h1>
    <p class="lede">The interrupted scroll: the feed's vertical line, held still by the dot. Every
    tile below is drawn with its exact colours in the light and dark appearances, at home-screen,
    settings, and notification sizes, and beside the siblings. Click a light icon to put it on
    both home screens; shortlist the tiles worth finishing.</p>
    <p class="rule"><strong>Family rule.</strong> The app system allows one neutral tile, and
    kento's sumi holds it. Graphite, soft graphite, stone, pebble, and paper are neutrals: choosing
    one means changing that rule in <code>kafkade/brand</code> first. Bronze and the light hues need
    no change.</p>
  </div>
  {{HERO}}
  <div class="tray" aria-live="polite"><b>Shortlist</b><span class="chosen"></span>
    <button type="button" class="copy" disabled>Copy shortlist</button></div>
</header>
<main>
<section class="stage" aria-label="Home screens">
  {{PHONE_LIGHT}}
  {{PHONE_DARK}}
  <p class="stage-note">The same tile on a light and a dark home screen. Siblings show their light
  icons, dimmed in dark mode to approximate their dark ones.<span class="now"></span></p>
</section>
{{SECTIONS}}
<p class="foot">Generated by <code>build.py</code> in this folder, which measures every figure with
<code>kafkade/brand</code> <code>tools/contrast.py</code>. The <code>&lt;tile&gt;.svg</code> files are the light icons.</p>
</main>
<script>
const cards = [...document.querySelectorAll(".card")], now = document.querySelector(".now");
function show(slug) {
  const card = cards.find((c) => c.dataset.slug === slug);
  if (!card) return;
  for (const c of cards) c.classList.toggle("is-shown", c === card);
  for (const slot of document.querySelectorAll(".slot")) {
    const tpl = card.querySelector(slot.dataset.appearance === "dark" ? ".tpl-dark" : ".tpl-light");
    slot.replaceChildren(tpl.content.cloneNode(true));
  }
  now.textContent = `showing: ${card.dataset.name}`;
}
document.querySelectorAll("[data-show]").forEach((b) => b.addEventListener("click", () => show(b.dataset.show)));

const KEY = "cork-round-4-shortlist", chosen = document.querySelector(".chosen"), copy = document.querySelector(".copy");
const boxes = [...document.querySelectorAll(".pick input")];
const q = new URLSearchParams(location.search);
let saved = [];
try { saved = JSON.parse(localStorage.getItem(KEY) || "[]"); } catch { saved = []; }
const fromUrl = (q.get("pick") || "").split(",").map((s) => s.trim()).filter(Boolean);
for (const b of boxes) b.checked = (fromUrl.length ? fromUrl : saved).includes(b.value);
function render() {
  const picked = boxes.filter((b) => b.checked);
  chosen.replaceChildren();
  for (const b of boxes) b.closest(".card").classList.toggle("is-picked", b.checked);
  if (!picked.length) { const e = document.createElement("span"); e.className = "empty"; e.textContent = "nothing yet"; chosen.append(e); }
  for (const b of picked) {
    const a = document.createElement("a"); a.href = `#${b.value}`; a.textContent = b.closest(".card").dataset.name; chosen.append(a);
  }
  copy.disabled = !picked.length;
  try { localStorage.setItem(KEY, JSON.stringify(picked.map((b) => b.value))); } catch { /* private mode */ }
}
boxes.forEach((b) => b.addEventListener("change", render));
copy.addEventListener("click", async () => {
  const text = boxes.filter((b) => b.checked).map((b) => b.closest(".card").dataset.name).join(", ");
  try { await navigator.clipboard.writeText(text); copy.textContent = "Copied"; } catch { copy.textContent = text; }
  setTimeout(() => { copy.textContent = "Copy shortlist"; }, 1600);
});
render();
show(q.get("show") || "graphite");
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
