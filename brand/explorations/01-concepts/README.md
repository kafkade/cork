# cork · round 1: concepts

Twelve concepts for cork's mark, drawn as exact SVG on the 1024 grid with the 96-unit
stroke and one ember dot. They follow the
[kafkade app system](https://github.com/kafkade/brand/blob/main/docs/app-system.md) and
[playbook](https://github.com/kafkade/brand/blob/main/docs/playbook.md). This round is
temporary here; it moves to `kafkade/brand` `explorations/cork/01-concepts/` when the
maintainer archives it.

The name's idea: **put a cork in it**. Stop for now, keep the bottle. The concepts spread
across the object (a cork, a neck), the mechanism (a loop plugged, a lid, a hold), the
family syntax (dot, then a sign), and the letter c.

Open [`preview.html`](preview.html) to see every concept beside the six siblings, at 60,
29, and 16 px, on nine tiles, and in the dark appearance. `python3 build.py` regenerates
the SVGs and the page (it needs a `kafkade/brand` checkout next to this repository for
the sibling icons and fonts).

## Early reads

- **Hold their shape and read as intended:** 02 stained-end (the cork itself, the most
  ownable), 03 corked-loop (the feed's loop, plugged), 08 held.
- **Hold their shape but read as something else:** 04 c-corked (Pac-Man), 05 cork-top
  (a target), 06 lid (a lamp or a pin), 10 off (the system toggle), 11 narrows (an
  hourglass).
- **Lose the idea:** 01 in-the-neck and 12 bottle-cork read as a figure; 07
  dot-then-wall is mute; 09 inset reads as a cup or a bin.

## Colours

Shapes are drawn on graphite `#403E3C`, a neutral, so the shape is judged first. The
preview tries eight tiles beyond the registry's candidates, as the maintainer asked:

| Tile | Hex | Glyph | Note |
| --- | --- | --- | --- |
| purple | `#5E409D` | paper | Registry candidate; clearest hue gap from ember |
| deep purple | `#4F3685` | paper | Drifts towards ldgr's navy |
| plum | `#641F46` | paper | Magenta-800; close to kento's sumi in lightness |
| cork brown | `#71320D` | paper | Orange-800; the colour of cork, but close in hue to ember |
| bronze | `#503D02` | paper | Yellow-850; cork-bark brown |
| pine | `#164F4A` | paper | Cyan-800; watch toku's teal |
| lavender | `#C4B9E0` | ink | Purple-200; a light tile where bare ember reaches 3.5 : 1 |
| mint | `#87D3C3` | ink | Cyan-200; a light tile, bare ember 3.7 : 1 |

Contrast figures come from `kafkade/brand` `tools/contrast.py` (paper glyphs 7.6–11.2 : 1,
ink glyphs 8.1–8.6 : 1, dark-mode glyphs on night 6.4–9.9 : 1). A colour is registered
only once the mark is final.

## Next

Superseded by [round 2](../02-directions/README.md), which tries new directions.
