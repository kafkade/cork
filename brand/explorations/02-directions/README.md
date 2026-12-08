# cork · round 2: directions

Fourteen new directions for cork's mark, drawn as exact SVG on the 1024 grid with the
96-unit stroke and one ember dot that does a job, following the
[kafkade app system](https://github.com/kafkade/brand/blob/main/docs/app-system.md) and
[playbook](https://github.com/kafkade/brand/blob/main/docs/playbook.md). Round 1 is kept
as history in [`../01-concepts/`](../01-concepts/README.md).

What the mark should carry: **put a cork in it**, stop for now and keep the bottle. In
the product, that's a pause, not a full stop: a held moment before an app opens, a
focus session you choose to end. The directions spread across four families:

| Family | Directions | The dot is… |
| --- | --- | --- |
| The object | 01 cork, 02 stopper, 14 float | the stained end, the seal, the cork afloat |
| Punctuation | 03 comma, 04 semicolon, 05 colon, 07 aside | the pause in the sentence |
| Music notation | 06 fermata, 09 rest | the held note, the silence |
| Mechanism | 08 interrupted, 10 timer, 11 dial, 13 threshold | what stops the swipe, the session, the step |
| Letter | 12 c-terminal | the c's ball terminal |

Punctuation and notation continue the family's typographic thread: toku's pilcrow,
ldgr's equals sign, rook's repeat sign, and kento's quotation mark.

Open [`preview.html`](preview.html) to see every direction beside the six siblings, at
60, 29, and 16 px, on a home screen (click an icon), on ten tiles, and in the dark
appearance. Shortlist the ones worth refining and use **Copy shortlist**; the page
remembers picks and accepts `?pick=03,06` for sharing. `python3 build.py` regenerates
the SVGs and the page (it needs a `kafkade/brand` checkout next to this repository).

## How the dot sits

- **On graphite and the other dark tiles**, ember is under 2.5 : 1, so a free dot sits
  on a paper seat, as in toku, fond, and rook.
- **On the light tiles** (cork, lavender, mint) bare ember passes (3.5–4.0 : 1), so the
  seat is dropped and strokes run straight into the dot.
- **In the dark appearance** the dot is bare bright ember, as the system requires.
- **A dot set into a solid shape** (01 cork, 02 stopper) keeps a cut-out ring in every
  appearance, as rook's final mark does.

## Early reads

- **Read as intended at 16 px:** 02 stopper, 03 comma, 04 semicolon, 06 fermata,
  11 dial, 12 c-terminal.
- **Hold their shape but read as something else:** 01 cork (a pill or a battery),
  05 colon (close to rook's repeat sign), 07 aside (an eye or a radio button),
  08 interrupted (a "no" sign), 09 rest (a 7), 10 timer (a spinner), 13 threshold (a
  mouse hole or a tombstone), 14 float (a slider or a hat).
- **Family fit:** 03 comma is the closest to kento (one ball and tail beside kento's
  two); 04 semicolon and 06 fermata are distinct from every sibling.
- **Recommendation, not a decision:** take 06 fermata (the clearest meaning: a pause
  held on purpose, and a silhouette no sibling shares), 04 semicolon (pause, then carry
  on), and 02 stopper (the only object that says *cork*) into round 3.

## Colours

Shapes are judged on graphite `#403E3C` first. The preview also tries purple
`#5E409D`, deep purple `#4F3685`, plum `#641F46`, cork brown `#71320D`, bronze
`#503D02`, pine `#164F4A`, and three light tiles with an ink glyph: cork `#FCC192`
(orange-150, the colour of cork), lavender `#C4B9E0`, and mint `#87D3C3`. Figures come
from `kafkade/brand` `tools/contrast.py`: paper glyphs 7.6–11.2 : 1, ink glyphs
8.1–9.4 : 1, dark-mode glyphs on night 6.4–9.9 : 1. Colour is decided after the shape.
