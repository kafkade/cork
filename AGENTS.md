# Agent instructions

## Start here

Read [PROJECT-BRIEF.md](PROJECT-BRIEF.md) before starting work. It records what the
maintainer has decided; this file defines how agents work. Keep both consistent when
the maintainer approves a change. This is the only agent-instruction file; do not add
tool-specific copies such as `.github/copilot-instructions.md`. `CLAUDE.md` exists only
to import this file for Claude Code (`@AGENTS.md`); never add instructions to it.

Do not turn a recommendation into a decision. Ask before resolving choices that
materially affect scope, architecture, privacy, or what gets blocked.

## Current state

- Building the alpha, foundations in progress. The Rust workspace (`crates/cork-core`,
  `crates/cork-ffi`), the `apple/CorkKit` Swift package, and the iPhone project
  (`apple/project.yml`: a placeholder app and four extension stubs) exist; no feature
  is built yet ([docs/roadmap.md](docs/roadmap.md)). Bundle identifiers are permanent
  ([ADR 0008](docs/adr/0008-bundle-identifiers.md)). cork uses kafkade-core for
  common modules (encrypted storage, backups, sync) rather than its own versions.
- **cork** is lowercase everywhere: wordmark, display name, docs, and prose, even
  at the start of a sentence. The endorsement line is **by kafkade**.
- `brand/` holds generated files drawn upstream by kafkade and copied in. Never edit,
  add, or regenerate them here; CI checks them against `brand/SHA256SUMS`. Ask the
  maintainer for any change to the mark or icons.
- iPhone first. Never add Mac destinations to the iPhone target; the Mac app is a
  separate later stage.

## Product constraints

1. **On-device only.** No account, server, analytics, crash reporting, or
   third-party SDKs. cork never transmits user data; exports are explicit. (The
   user's own device or iCloud backups are the OS's, and the docs say so.)
2. **Calm, not punitive.** No streak shaming, guilt copy, or dark patterns.
3. **Never strand the user.** Every block can be ended with **Stop all** unless the
   user chose a stricter mode (not in alpha). Shields must end on time even when the
   app isn't running; prove it on device, don't assume it.
4. **Apple-first.** Native SwiftUI and platform APIs. Blocking on iPhone uses only
   the Screen Time APIs ([ADR 0002](docs/adr/0002-screen-time-api-only.md)).
5. **Incremental delivery.** Build the requested slice end to end. No speculative
   servers, sync, plugin systems, or platform scaffolds.
6. **Open source.** Keep code and docs public-ready. Never commit personal data,
   usage data, secrets, provisioning profiles, or signing credentials. cork is
   AGPL-3.0-only with the [names policy](TRADEMARKS.md). Every new dependency's
   licence must allow AGPL-3.0, and material from elsewhere is listed in
   [THIRD_PARTY.md](THIRD_PARTY.md) with its own terms.

Opal, Jomo, and one sec are functional references, not sources of code, copy,
branding, or assets.

## Architecture boundaries

See [docs/architecture.md](docs/architecture.md).

- **Swift app:** SwiftUI, FamilyControls authorization and pickers, ManagedSettings
  stores, DeviceActivity scheduling, Live Activities, notifications.
- **Extensions** (DeviceActivityMonitor, ShieldConfiguration, ShieldAction,
  DeviceActivityReport): Swift only, small, no Rust
  ([ADR 0003](docs/adr/0003-rust-core-boundary.md)). The monitor reads a small
  versioned policy snapshot from the App Group.
- **Rust core:** Pomodoro and session state machines, schedule and rule evaluation,
  policy compilation into per-rule store contents
  ([ADR 0006](docs/adr/0006-rule-precedence.md)), session history. No platform I/O.
- **Usage data** stays inside the DeviceActivityReport extension. Never copy it to
  the App Group, app storage, or Rust.

## Spec-Driven Workflow

cork uses [Spec Kit](https://github.com/github/spec-kit) v1.5.0 with the kafkade
preset (`presets/kafkade` in `kafkade/agentkit`), adopted 2026-12-13.
`.specify/memory/constitution.md` points back to this file; this file stays
authoritative. The Claude integration's skills in `.claude/skills/` serve both Claude
Code and Copilot CLI.

Choose the lightest layer that is safe:

1. **Release contract:** requirement IDs in
   [docs/release-alpha.md](docs/release-alpha.md). Scope changes need maintainer
   approval and matching updates to the roadmap and milestone.
2. **Issue:** the default for one PR-sized change, with scope, requirement IDs, and
   acceptance criteria. The feature form's "Needs a spec?" checklist lists the
   triggers for layer 3; confirm it during triage. Issues that need a spec carry the
   `spec` label, and each issue's Delivery section lists its requirement IDs. Stage
   tracking issues carry `release`: completing one cuts a release. The current
   stage's tracking issue is the roadmap issue (`Roadmap: <stage>`, now #26): it
   orders the work by priority (P0, P1, P2) in its body and sub-issues, and a
   session's `Session handoff:` issue goes first in it. Keep both orders in step
   with [docs/roadmap.md](docs/roadmap.md).
3. **Spec Kit feature** in `specs/NNN-short-name/`, created with `/speckit-specify`,
   `/speckit-plan`, `/speckit-tasks`, and `/speckit-implement`. Required when a change
   touches persisted data or formats (the policy snapshot, session history and its
   migrations); encryption, recovery, or sync; the UniFFI surface; adds a user
   journey; spans several PRs; or has open decisions with real trade-offs.
4. **ADR** in `docs/adr/` for lasting trade-offs found while planning; `Proposed`
   until the maintainer accepts it.

Run one Spec Kit command per maintainer request, then stop. The maintainer accepts the
spec before planning and the plan before tasks, and separately authorizes
implementation. Record an approval in an artifact's Approval table only when the
maintainer states it. Optional `/speckit-clarify`, `/speckit-analyze`, and
`/speckit-checklist` runs do not replace approval.

Each Spec Kit feature lives on its own branch. `/speckit-specify` creates it through
Spec Kit's Git extension, from the default branch, with the same `NNN-short-name` as
its spec directory. Use `/speckit-kafkade-switch` to move between features: it
stashes unfinished work under the branch's name, switches, fast-forwards, restores
that branch's stash, and points `.specify/feature.json`, which Git ignores, at the
branch's spec. The preset replaces the extension's auto-commit with
`/speckit-git-commit`, which stages the work and proposes a commit without making
it. Do not edit generated files under `.specify/` or `.claude/skills/` by hand;
change the preset in agentkit and update it with `specify preset update`. Spec Kit's
scripts need a Python with PyYAML: if a command reports that PyYAML is required, set
`SPECKIT_PYTHON_EXECUTABLE` as the preset README describes rather than installing
packages into the system Python.

## Specs and releases

A spec is not a release. Specs and issues add user-facing entries under `Unreleased`
in `CHANGELOG.md` as they merge. The maintainer cuts a release when a coherent set is
ready (a roadmap stage from [ADR 0001](docs/adr/0001-release-stages-and-roadmap.md),
or a build worth installing); cork has no release procedure beyond that yet. Choose
the bump from what accumulated:

- Before 1.0: features or incompatible changes bump the minor version; fixes-only
  releases bump the patch.
- From 1.0: Semantic Versioning, with incompatible changes as major.

Release notes name the specs they include and call out persisted format changes that
older builds can't read. The policy snapshot version
([ADR 0003](docs/adr/0003-rust-core-boundary.md)) and, once it exists, the session
history schema version stay independent of the app version.

## Git policy

**Agents never create a commit; the maintainer makes every one.** Within that rule,
agents may:

- read Git state, and `git fetch`;
- stage with `git add`;
- create and switch branches with `git switch`, `/speckit-specify`, and
  `/speckit-kafkade-switch`;
- `git stash push` with a message, and `git stash pop` or `git stash apply`;
- update with `git pull --ff-only`;
- push a feature branch the maintainer has committed to, with
  `git push -u origin <branch>` the first time.

Agents never commit or amend, merge, rebase, cherry-pick, revert, reset, restore or
check out files over changes, clean, tag, drop or clear stashes, delete branches,
force-push, or push the default branch. They don't create or change pull requests,
issues, or milestones unless the maintainer asks.

After each change, stage it and propose a commit as `/speckit-git-commit` describes:
show the staged files and a ready `git commit -m '…'` command with a message in this
repository's commit style, then stop. The maintainer reviews, edits, and runs it.

## Pull requests and changelog

- PR titles use conventional commits, with a scope when useful: `feat(blocking): …`,
  `fix(focus): …`, `docs: …`, `test: …`, `refactor: …`, `chore: …`.
- Fill every section of `.github/pull_request_template.md`.
- Add user-facing changes under `## [Unreleased]` in `CHANGELOG.md`.

## CI and branch protection

Repository settings, labels, and branch protection are managed with OpenTofu in
`kafkade/github-infra` (`repos/cork/`). The aggregate **`CI Pass`** job in
`.github/workflows/ci.yml` is the intended required check; child jobs can change as
long as they stay in its `needs`. Renaming `CI Pass`, or adding a required check, needs
the matching change in github-infra, or PRs are blocked. Always flag it. The child
jobs are `Markdown` (which also checks `brand/SHA256SUMS`), `Rust` (Linux), and
`Apple` (macOS: the `CorkKit` tests on an iOS simulator, then the app built unsigned
for the simulator and a device). CI has no path routing yet: every change runs all
three, and Spec Kit paths (`specs/`, `.specify/`, `.claude/`) need nothing beyond
Markdown lint. Lint covers `specs/` but
not the generated `.specify/` and `.claude/` files. Node is pinned in
`.node-version`, `package.json`, and the workflow (with its checksum); change all
three together. Rust is pinned by `rust-toolchain.toml` and `Cargo.lock`, and the
`Apple` job selects Xcode by path. Its only download is XcodeGen, pinned by version
and SHA-256 in `scripts/install-xcodegen.sh`.

`package.json` overrides `katex` to `^0.18.2` (a low-severity advisory below 0.18.2):
`markdownlint-cli2` 0.24.2 reaches it through `micromark-extension-math`, which still
pins `katex@^0.16`, so Dependabot can't update it. Remove the override once
`micromark-extension-math` accepts a patched KaTeX.

Actions are SHA-pinned and limited to an allowlist (`actions/checkout`). Run tools as
shell steps with locked versions rather than adding new actions.

## ADRs

Architecture decisions live in `docs/adr/NNNN-short-title.md` with a status
(Proposed, Accepted, Superseded). Only the maintainer accepts an ADR.

## Validate

```sh
npm ci --ignore-scripts --no-fund --no-audit
npm run lint:markdown
bash scripts/check-rust.sh            # fmt, clippy -D warnings, tests (any host)
bash scripts/build-corkkit.sh simulator --probes  # Apple Silicon macOS: core for the CorkKit tests
bash scripts/test-corkkit.sh          # CorkKit tests on an iOS 26.5 simulator
bash scripts/build-app.sh             # project, then app + extensions unsigned; checks the bundle
```

`build-corkkit.sh` leaves out the test-only `probes` unless given `--probes`, and
`build-app.sh` always rebuilds the core without them, then fails if a probe symbol
reaches the app or the core reaches an extension (`scripts/check-app-bundle.sh`).
It also builds Debug for the simulator, so Debug-only code compiles in CI, and fails
if the Debug-only device proof screen (#4) reaches a Release build. The generated
`apple/cork.xcodeproj` is ignored; change `apple/project.yml`.
`bash scripts/run-device.sh` signs a Debug build with `CORK_TEAM_ID` from the
maintainer's shell and runs it on a connected iPhone; never write the team ID into
the repository.

`CORK_SIMULATOR` picks the simulator by name (default `iPhone 17 Pro`). Other
kafkade projects share that simulator, so run cork's tests on a dedicated one, for
example one created with
`xcrun simctl create "cork iPhone 17 Pro" "iPhone 17 Pro" com.apple.CoreSimulator.SimRuntime.iOS-26-5`.
Generated bindings, `CorkFFI.xcframework`, and `target/` are ignored; never commit
them ([ADR 0007](docs/adr/0007-core-errors-and-panics.md) covers the core's error
rules).
