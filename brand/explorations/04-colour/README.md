# cork · round 4: colour

The maintainer chose **11 interrupted-scroll** from [round 3](../03-refine/README.md): the
feed's vertical line, held still by the dot. They like graphite, and asked to see lighter
options. This round draws that one mark on twelve tiles, each with its exact colours in
the light and dark appearances, at 60, 29, and 16 px, beside the siblings, and on a light
and a dark home screen. Open [`preview.html`](preview.html), click an icon to put it on
the home screens, and shortlist the tiles worth finishing. `python3 build.py` regenerates
the page and the `<tile>.svg` light icons, measuring every figure with `kafkade/brand`
`tools/contrast.py`.

The line now stops at 228–796 so its round caps stay inside the family's 180–844 glyph
area; round 3's drawing overshot by about 40 units.

## The family rule

The app system allows **one neutral tile**, and kento's sumi `#282726` holds it ("a second
neutral app would blur the family; pick a hue instead"). Graphite, soft graphite, stone,
pebble, and paper are all neutrals, so choosing one means changing that rule in
`kafkade/brand` `docs/app-system.md` first. Bronze and the light hues need no change.

## Tiles

| Tile | Hex | Line | Dot | Dark line on night | Note |
| --- | --- | --- | --- | --- | --- |
| graphite | `#403E3C` | paper 10.4 : 1 | on a paper seat | `#B7B5AC` 8.4 : 1 | Neutral; same dark line as kento |
| soft graphite | `#575653` | paper 7.1 : 1 | on a paper seat | `#CECDC3` 10.8 : 1 | Neutral; the lightest grey a paper line still clears |
| bronze | `#503D02` | paper 10.2 : 1 | on a paper seat | `#F6E2A0` 13.4 : 1 | Yellow-850; no rule change |
| stone | `#B7B5AC` | ink 7.3 : 1 | bare, 3.1 : 1 | `#B7B5AC` 8.4 : 1 | Neutral; same dark line as kento |
| pebble | `#DAD8CE` | ink 10.4 : 1 | bare, 4.5 : 1 | `#DAD8CE` 12.0 : 1 | Neutral; graphite inverted |
| paper | `#F2F0E5` | ink 13.0 : 1 | bare, 5.6 : 1 | `#E6E4D9` 13.5 : 1 | Neutral; the inverse of kento, common on home screens |
| cork | `#FCC192` | ink 9.4 : 1 | bare, 4.0 : 1 | `#FCC192` 10.8 : 1 | Orange-150; brega's yellow is the nearest sibling |
| peach | `#FED3AF` | ink 10.8 : 1 | bare, 4.6 : 1 | `#FED3AF` 12.4 : 1 | Orange-100 |
| lavender | `#C4B9E0` | ink 8.1 : 1 | bare, 3.5 : 1 | `#C4B9E0` 9.3 : 1 | Purple-200; the clearest hue gap from every sibling |
| lilac | `#E2D9E9` | ink 10.9 : 1 | bare, 4.7 : 1 | `#E2D9E9` 12.6 : 1 | Purple-100; close to a neutral |
| mist | `#BFE8D9` | ink 11.2 : 1 | bare, 4.8 : 1 | `#BFE8D9` 12.9 : 1 | Cyan-100; toku's teal is the nearest sibling |
| blush | `#FCCFDA` | ink 10.7 : 1 | bare, 4.6 : 1 | `#FCCFDA` 12.3 : 1 | Magenta-100 |

Mid greys between soft graphite and stone (base-600, base-500) are left out: neither a
paper nor an ink line reaches the system's 6 : 1 on them.

## Early reads

- Graphite is the calmest and the most "off" — fitting for a blocker — but it is a
  neutral and shares kento's dark line.
- Of the lighter options, **lavender** keeps graphite's quiet while being a hue no sibling
  uses; **pebble** is the closest to "graphite, but light" and is a neutral.
- Every light tile drops the paper seat: bare ember passes on all of them, so the dot
  reads larger and brighter, and the mark gets simpler.
- **Recommendation, not a decision:** lavender if the family rule stands; graphite or
  pebble only with a deliberate change to it.
