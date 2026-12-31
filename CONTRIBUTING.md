# Contributing to cork

cork is building its alpha: the Rust core, its Swift package, and a placeholder
iPhone app with its four Screen Time extensions exist; no feature is built yet. Discussion of the concept, the [roadmap](docs/roadmap.md), and the
[ADRs](docs/adr/) is welcome in issues. Please discuss changes to scope, privacy,
architecture, or what gets blocked before opening a pull request.

**Outside code isn't accepted for now.** cork is licensed AGPL-3.0-only, and kafkade
doesn't have a rule yet for taking in outside code that ships in the App Store
([why](https://github.com/kafkade/kafkade-core/blob/main/docs/licensing.md#what-it-costs)).
Bug reports and ideas are welcome as issues.

## Principles

Keep it on device, calm, and impossible to get stuck in. See
[AGENTS.md](AGENTS.md#product-constraints) for the constraints every change keeps.

## Pull requests

- Start from an issue. Issues labelled `spec` (persisted data or formats, the Rust–Swift
  boundary, new user journeys, several PRs, or open decisions) get a Spec Kit spec in
  `specs/` first; see [AGENTS.md](AGENTS.md#spec-driven-workflow). Cite the
  requirement IDs from [docs/release-alpha.md](docs/release-alpha.md), listed in each
  issue's Delivery section.
- Title in conventional-commit form: `feat(blocking): …`, `fix(focus): …`, `docs: …`.
- Fill in the pull request template, including how you verified the change.
- Add user-facing changes under `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
- Never include personal usage data, provisioning profiles, or signing material.

## Checks

```sh
npm ci --ignore-scripts --no-fund --no-audit
npm run lint:markdown
bash scripts/check-rust.sh
bash scripts/build-corkkit.sh simulator --probes
bash scripts/test-corkkit.sh
bash scripts/build-app.sh
```

The Rust checks run on any host with rustup, which installs the toolchain pinned in
`rust-toolchain.toml`. Testing `CorkKit` and building the app need Apple Silicon macOS
and Xcode with the iOS 26.5 simulator runtime; set `CORK_SIMULATOR` to choose the
simulator for the tests by name. `build-app.sh` downloads the pinned XcodeGen into
`target/`, generates `apple/cork.xcodeproj` from `apple/project.yml` (edit that file,
not the generated project), and builds the app and its extensions unsigned (Release,
and Debug for the simulator); pass `all` to add a device build.

### Running on an iPhone

Screen Time features only work on a real device, and signing them needs a paid Apple
Developer team: a free Personal Team can't get the Family Controls entitlement.

1. Turn on Developer Mode on the iPhone (Settings > Privacy & Security > Developer
   Mode; it appears after the iPhone has been connected to Xcode once) and pair it
   with your Mac.
2. Sign Xcode in to your team, and export your team ID in your shell, never in the
   repository: `export CORK_TEAM_ID=<team ID>`.
3. Run `bash scripts/run-device.sh`. It builds the Debug app, signs it, installs it
   on the connected iPhone, and launches it. Set `CORK_DEVICE` to an identifier if
   more than one iPhone is available.

Debug builds have a **Device proof** screen (top bar) to check authorization, Apple's
picker, one shield, and **Stop all** on the device (#4). It never ships in Release
builds.

## License

All of cork is licensed [AGPL-3.0-only](LICENSE), following kafkade's
[licensing decision](https://github.com/kafkade/kafkade-core/blob/main/docs/licensing.md).
Outside code isn't accepted until there is a rule for it. The cork name, mark and
icons are covered by the [names policy](TRADEMARKS.md), not by the licence. Material
from elsewhere keeps its own terms; see [THIRD_PARTY.md](THIRD_PARTY.md).
