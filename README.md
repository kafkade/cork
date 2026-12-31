<!-- markdownlint-disable MD033 MD041 -->
<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/assets/cork-lockup-horizontal-night.svg">
    <img alt="cork" src="brand/assets/cork-lockup-horizontal-paper.svg" width="300">
  </picture>
</h1>
<!-- markdownlint-enable MD033 MD041 -->

> Put space between you and your phone. A calm, private, free, and open-source
> distraction blocker and focus timer for iPhone, by kafkade.

**Status: building the alpha.** The Rust core and a placeholder iPhone app build; there
is nothing to install yet. The plan, from the first testable alpha to 1.0 and later, is in
[docs/roadmap.md](docs/roadmap.md).

## What it will do

- **Focus sessions:** block chosen apps, categories, and websites for a while.
- **Schedules:** block them during recurring windows, such as weekday mornings.
- **Pause before opening:** a breath and an intention before a chosen app opens.
- **Pomodoro:** work and break cycles that block during work.
- **Usage report:** where today's and this week's screen time went, on device.

It is built on Apple's Screen Time frameworks. There is no account, no server, and
no tracking; Apple gives the cork app only opaque tokens for the apps you pick.

## Documents

| Document | What it covers |
| --- | --- |
| [PROJECT-BRIEF.md](PROJECT-BRIEF.md) | Decisions and open questions |
| [PRODUCT.md](PRODUCT.md) | Users, purpose, positioning, privacy promise (draft) |
| [docs/concept.md](docs/concept.md) | The concept: flows, feature map, platform limits, risks |
| [docs/architecture.md](docs/architecture.md) | Targets, what runs where, timing |
| [docs/release-alpha.md](docs/release-alpha.md) | The Alpha's scope and requirement IDs |
| [docs/roadmap.md](docs/roadmap.md) | Alpha, Beta, 1.0, and later |
| [docs/adr/](docs/adr/) | Architecture decisions |
| [docs/naming.md](docs/naming.md) | How the name was chosen |
| [brand/brand-guidelines.md](brand/brand-guidelines.md) | The logo files and how to use them |

## License

[AGPL-3.0-only](LICENSE), all of cork. Anyone who distributes a changed version
must offer its source. The cork name, mark and icons aren't part of the licence;
see the [names policy](TRADEMARKS.md). Material from elsewhere, such as Spec Kit,
keeps its own terms; see [THIRD_PARTY.md](THIRD_PARTY.md). cork has made no
release, so nothing was ever released under its earlier MIT licence.

Why: kafkade's [licensing decision](https://github.com/kafkade/kafkade-core/blob/main/docs/licensing.md),
applied to cork on 2026-12-31.
