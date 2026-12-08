# Agent instructions

## Start here

Read [PROJECT-BRIEF.md](PROJECT-BRIEF.md) before starting work. It records what the
maintainer has decided; this file defines how agents work. Keep both consistent when
the maintainer approves a change. This is the only agent-instruction file; do not add
tool-specific copies such as `.github/copilot-instructions.md`.

Do not turn a recommendation into a decision. Ask before resolving choices that
materially affect scope, architecture, privacy, or what gets blocked.

## Current state

- Concept stage. No Xcode project or Rust crates yet; the first alpha issues create
  them ([docs/roadmap.md](docs/roadmap.md)).
- **cork** is lowercase everywhere: wordmark, display name, docs, and prose, even
  at the start of a sentence. The endorsement line is **by kafkade**.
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
   usage data, secrets, provisioning profiles, or signing credentials.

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

## Git policy

- **Agents never commit, push, branch, merge, rebase, reset, revert, cherry-pick,
  tag, or drop stashes.** This applies to all agents and sub-agents, including
  cleanup work.
- Read-only Git is fine (`status`, `diff`, `log`, `show`, `branch --list`), and so is
  staging (`git add`, `git mv`, `git stash push`).
- Present changes and let the maintainer commit. The initial `git init` was a
  one-time maintainer-approved exception.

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
the matching change in github-infra, or PRs are blocked. Always flag it. Node is
pinned in `.node-version`, `package.json`, and the workflow (with its checksum);
change all three together.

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
```
