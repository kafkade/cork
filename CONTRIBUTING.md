# Contributing to cork

cork is building its alpha: the Rust core and its Swift package exist, and the app
doesn't yet. Discussion of the concept, the [roadmap](docs/roadmap.md), and the
[ADRs](docs/adr/) is welcome in issues. Please discuss changes to scope, privacy,
architecture, or what gets blocked before opening a pull request.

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
bash scripts/build-corkkit.sh
bash scripts/test-corkkit.sh
```

The Rust checks run on any host with rustup, which installs the toolchain pinned in
`rust-toolchain.toml`. Building and testing `CorkKit` needs Apple Silicon macOS and
Xcode with the iOS 26.5 simulator runtime; set `CORK_SIMULATOR` to choose the
simulator by name.
