# cork · round 3: refine

The maintainer chose two round-2 directions: **05 colon** and **08 interrupted**, on
graphite or bronze. This round tries six variants of each, every one aimed at a risk
round 2 named. Open [`preview.html`](preview.html) to compare them beside the siblings,
at 60, 29, and 16 px, on a home screen, and in the dark appearance, and shortlist the
ones to finish. `python3 build.py` regenerates the SVGs and the page.

## The colon: the pause before what follows

| # | Variant | Aimed at |
| --- | --- | --- |
| 01 | colon | Round 2's drawing, for reference |
| 02 | colon-balanced | Two points of equal weight, closer: a typeset colon, not two buttons |
| 03 | colon-oblique | Leans like italic type, so it separates from rook's upright repeat sign |
| 04 | colon-grotesk | A squared upper point, as Space Grotesk draws its colon |
| 05 | colon-stopper | The colon inside a cork-shaped capsule: the name and the object together |
| 06 | colon-wide | A small paper point, a large ember dot: the pause gets the room |

## The interrupted swipe: the dot in the way

| # | Variant | Aimed at |
| --- | --- | --- |
| 07 | interrupted | Round 2's drawing, for reference |
| 08 | interrupted-flick | Steeper, like a real upward flick, so it stops reading as ø |
| 09 | interrupted-stopped | The stroke ends at the dot instead of crossing it |
| 10 | interrupted-arc | A thumb's curved swipe instead of a straight line |
| 11 | interrupted-scroll | The feed's vertical scroll, held still by the dot |
| 12 | interrupted-late | The dot near the end of the stroke: the swipe runs, then stops |

## Early reads

- **Clearest:** 02 colon-balanced and 03 colon-oblique keep the colon's calm and read
  at 16 px; the lean in 03 is the strongest separation from rook. 08 flick and 11
  scroll lose the "no" sign read that round 2's 07 had.
- **Weaker:** 05 colon-stopper reads as a traffic light or a zero at 16 px. 06 loses
  its small point at 16 px. 09 stopped is a magnifying glass, the playbook's known
  pitfall for a circle on a diagonal handle, and 12 edges toward one. 10 arc breaks
  into two pieces at small sizes.
- **Recommendation, not a decision:** 03 colon-oblique or 08 interrupted-flick.

## Colour

| Tile | Hex | Paper glyph | Dark glyph on night | Note |
| --- | --- | --- | --- | --- |
| bronze | `#503D02` | 10.2 : 1 | `#F6E2A0` 13.4 : 1 | Yellow-850; the dark glyph is kept pale so it stays clear of brega's yellow |
| deep bronze | `#3A2D04` | 13.1 : 1 | `#F6E2A0` 13.4 : 1 | Yellow-900; close to kento's sumi in lightness |
| amber | `#664D01` | 7.8 : 1 | `#F6E2A0` 13.4 : 1 | Yellow-800; drifts toward fond's olive |
| graphite | `#403E3C` | 10.4 : 1 | `#B7B5AC` 8.4 : 1 | A neutral: the system allows one neutral tile, and kento's sumi holds it |

Measured with `kafkade/brand` `tools/contrast.py`. Ember is under 2.5 : 1 on all four
(1.3–2.1 : 1), so a free dot sits on paper, and the dark appearance uses bare bright
ember. Choosing graphite would need the family rule changed in `kafkade/brand`
`docs/app-system.md` first.
