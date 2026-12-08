# cork — Brand Guidelines

cork is a kafkade app. It shares the kafkade app system with its siblings
[brega](https://github.com/kafkade/brega/blob/main/brand/brand-guidelines.md),
[toku](https://github.com/kafkade/toku/blob/main/brand/brand-guidelines.md),
[fond](https://github.com/kafkade/fond/blob/main/brand/brand-guidelines.md),
[ldgr](https://github.com/kafkade/ldgr/blob/main/brand/brand-guidelines.md),
[rook](https://github.com/kafkade/rook/blob/main/brand/brand-guidelines.md), and
[kento](https://github.com/kafkade/kento/blob/main/brand/brand-guidelines.md): the Flexoki
palette, Space Grotesk and IBM Plex, a flat mark on the rounded tile, and the ember dot as
the family signature. Each app owns one colour; cork's is stone, the family's light
neutral, beside kento's sumi, the dark one.

Open [preview.html](preview.html) in a browser to see every variation side by side. The
concept rounds that led here are in [explorations/](explorations/README.md), to be
archived in [kafkade/brand](https://github.com/kafkade/brand/tree/main/explorations).

## The mark

The feed's endless scroll, interrupted: one vertical line, and the ember dot standing in
it, holding it still. Put a cork in it: stop for now, keep the bottle.

- **The line** is the family's 96-unit stroke with round caps, centred on the grid and
  spanning 180–844.
- **The clearing** is a circle of radius 156 round the dot, the family's 56-unit gap. It
  cuts the line into two pieces that end in concave arcs. It is real geometry, not a
  painted disc, so it shows the tile, the wallpaper, or the glass behind in every
  appearance.
- **The dot** (radius 100) sits at 560, a little below centre, so the line above is
  longer: most of the scroll never happens.
- The name needs no explanation to work; its story is for the about screen and the
  website, not the icon.

## Name

- Always lowercase: **cork**, including the wordmark, the app's display name, and the
  start of a sentence.
- The endorsement line is **by kafkade**, set in IBM Plex Mono.

## Colour

| Name | Hex | Role |
| --- | --- | --- |
| Stone | `#B7B5AC` | Light tile. cork's own colour (Flexoki base-300). |
| Ink | `#282726` | The line on stone. |
| Light stone | `#CECDC3` | The line on the dark tile (Flexoki base-200). |
| Ember | `#AF3029` | The dot on stone and in lockups on paper. |
| Ember, dark | `#D14D41` | The dot in dark. |
| Night | `#1C1B1A` | Dark tile; wordmark on light backgrounds. |
| Paper | `#FFFCF0` | Light background; wordmark on dark. |

Ink on stone is 7.3 : 1 and ember on stone 3.1 : 1, so the dot needs no paper seat. Light
stone on night is 10.8 : 1, a step lighter than kento's `#B7B5AC`, so the two stay apart in
dark mode. Stone is the family's light neutral: kento's sumi is the dark one, and the app
system allows one of each. Figures come from `tools/contrast.py`; every app's tile colour
and measured contrast are in the
[colour registry](https://github.com/kafkade/brand/blob/main/docs/colour-registry.md).

## Typography

- **Wordmark:** Space Grotesk SemiBold, tracking −0.02em, outlined in the SVGs so it
  renders without the font installed.
- **Display:** Space Grotesk. **Body:** IBM Plex Sans. **Labels and code:** IBM Plex Mono.
- In the app, use the platform system fonts for interface text and keep the brand faces
  for marketing surfaces.

## Variations

| Use | File |
| --- | --- |
| App icon, light (default) | `assets/cork-icon-light.svg` |
| App icon, dark | `assets/cork-icon-dark.svg` |
| App icon, tinted | `assets/cork-icon-tinted.svg` |
| App icon, dimensional finish (marketing only) | `assets/cork-icon-dimensional.svg` |
| Single-colour glyph (menu bar, templates, favicons on busy backgrounds) | `assets/cork-glyph.svg` |
| Wordmark only | `assets/cork-wordmark.svg` |
| Horizontal lockup, light / dark backgrounds | `assets/cork-lockup-horizontal-paper.svg`, `assets/cork-lockup-horizontal-night.svg` |
| Horizontal lockup, on stone | `assets/cork-lockup-horizontal-stone.svg` |
| Stacked lockup, light / dark | `assets/cork-lockup-stacked-paper.svg`, `assets/cork-lockup-stacked-night.svg` |
| GitHub social preview | `social/banner-github-1280x640.png` (upload in repository settings) |

`cork-icon-*.svg` include the rounded tile and are for documents, websites, and
presentations. Use the full-bleed sources below for the real app icon.

## App icon

`assets/app-icon/` holds full-bleed squares with no rounded corners and no transparency;
iOS and macOS apply the mask:

- `cork-appicon-{light,dark,tinted}-1024.svg` and `.png`: one 1024×1024 image per iOS 26
  appearance.
- `layers/line.svg` and `layers/dot.svg`: separate foreground layers for Icon Composer
  (`.icon`), with stone `#B7B5AC` as the background fill. The same layers serve every
  appearance. Let the system add the Liquid Glass highlights; don't bake shadows or
  gradients into the layers.

## Clear space and minimum size

- Keep at least one dot diameter clear around the icon and around any lockup.
- The icon holds down to 16 px. Below 24 px in a lockup, drop "by kafkade".

## Don't

- Close the clearing, fill it with a disc, or let the line touch the dot.
- Move the dot to the line's end (it becomes a pin or a magnifying glass) or centre it
  exactly.
- Tilt the line: the diagonal version reads as a "no" sign.
- Put the dot on a paper seat on stone; it doesn't need one.
- Recolour the dot.
- Use brega's yellow, toku's teal, fond's olive, ldgr's navy, rook's blue, or kento's sumi
  as cork's tile.
- Set the wordmark in another typeface, in capitals, or with a capital C.
- Stretch, rotate, outline, or add effects to any asset.

## Rollout

Still to do: the app icon in the asset catalog when the Xcode project exists, the
lowercase display name, the social preview upload in repository settings, the website in
[kafkade/app-sites](https://github.com/kafkade/app-sites), and archiving the concept rounds
in `kafkade/brand`. Rules shared by every kafkade app live in
[kafkade/brand](https://github.com/kafkade/brand).

## Regenerating

Every SVG, `preview.html`, and `fonts/` are generated by [build.py](build.py). It holds
cork's mark, colours, and copy; the tile, wordmark, lockups, app icons, banner, and
preview come from the shared
[`kafkade_brand`](https://github.com/kafkade/brand/tree/main/kafkade_brand) generator,
pinned by commit in `requirements.txt`. Edit `build.py` rather than the outputs, then run
from the repository root:

```sh
python3 -m venv /tmp/cork-brand
/tmp/cork-brand/bin/pip install -r brand/requirements.txt
/tmp/cork-brand/bin/python brand/build.py
```

Export the PNGs from the SVGs at their native size with `rsvg-convert` (librsvg):

```sh
cd brand
for m in light dark tinted; do
  rsvg-convert -w 1024 -h 1024 -b "#000000" \
    "assets/app-icon/cork-appicon-$m-1024.svg" -o "assets/app-icon/cork-appicon-$m-1024.png"
done
rsvg-convert -w 1280 -h 640 social/banner-github-1280x640.svg -o social/banner-github-1280x640.png
```

Check each PNG has no alpha channel (`sips -g hasAlpha <file>`) before adding it to an
asset catalog.
