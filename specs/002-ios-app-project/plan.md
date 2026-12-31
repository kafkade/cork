# Implementation Plan: iPhone app project with four Screen Time extensions

**Branch**: `002-ios-app-project` | **Date**: 2026-12-31 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-ios-app-project/spec.md`

**Status**: Implemented 2026-12-31 (#62). Accepted and implementation authorized 2026-12-31.

## Summary

Create cork's iPhone project for issue [#3](https://github.com/kafkade/cork/issues/3).
`apple/project.yml` generates, with a pinned XcodeGen, the `cork` app and four
Swift-only extension stubs: monitor, shield configuration, shield action, and
report. They use the bundle identifiers in D1, recorded in the new
[ADR 0008](../../docs/adr/0008-bundle-identifiers.md). The App Group is on every
target except the report extension (D3). The app is a placeholder that shows the
core's version through `CorkKit` (D2). The core it links is built without `probes`:
`build-corkkit.sh` now builds without them unless asked, and the new `build-app.sh`
always rebuilds the core itself and then checks the built binaries for probe and
core symbols ([R2](research.md#r2-keeping-probes-out-of-the-app),
[R3](research.md#r3-proving-no-probes-and-no-core-in-the-extensions)). CI's macOS
job becomes `Apple`: it runs the `CorkKit` tests, then builds the app for the
simulator and an unsigned device (D4, D5). A spike on 2026-12-31 built and launched
this design locally ([research](research.md)).

## Technical Context

**Language/Version**: Swift 6 language mode (`SWIFT_VERSION` 6.0); Rust 1.100.1
(unchanged)

**Primary Dependencies**: SwiftUI, DeviceActivity, ManagedSettings,
ManagedSettingsUI (Apple frameworks); `CorkKit` (local package); XcodeGen 2.49.1
(build tool, pinned by SHA-256)

**Storage**: N/A (the App Group container exists; nothing is written to it)

**Testing**: `build-app.sh`'s built-in checks (build settings, entitlements files,
symbol scan); `CorkKit`'s XCTest suite, unchanged; a manual simulator launch.
No new unit tests: the stubs have no logic beyond `.close`.

**Target Platform**: iOS 26.5+, iPhone only; Apple Silicon macOS for building

**Project Type**: Mobile app (iOS) with app extensions, on top of the existing Rust
workspace and Swift package

**Performance Goals**: N/A. CI's `Apple` job should stay under its 60-minute
timeout.

**Constraints**: No Mac destinations (N-10); extensions don't link the core
(ADR 0003, N-06); no `probes` in the app (ADR 0007); no committed `.xcodeproj` or
signing material; only `actions/checkout` in CI; tools pinned by version and
checksum

**Scale/Scope**: 5 targets, about 6 small Swift files, 1 project file, 5 new or
changed scripts, 1 CI job changed, 1 ADR

No item needed clarification; [research.md](research.md) records each choice and
the spike's evidence.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Pre-research | Post-design |
| --- | --- | --- | --- |
| I. AGENTS.md governs | The spec's departure from "no implementation details" is recorded; nothing here contradicts `AGENTS.md`. | Pass | Pass |
| II. Product truth and scope | Traces to N-10, foundations for R-05 and R-10, and keeps N-02 and N-06; ADRs 0002–0004 and 0007. | Pass | Pass |
| III. Approval gates | D1 decided 2026-12-31; D2–D5 decided 2026-12-31 ("go with your recommendations"); plan accepted 2026-12-31; implementation authorized 2026-12-31. | Pass | Pass |
| IV. Evidence over claims | Every FR and SC has a command below. Signed and on-device behaviour is #4 and marked so. | Pass | Pass |
| V. Git and tracker boundaries | All changes staged, not committed; no PRs or issue edits. | Pass | Pass |
| VI. Specs are not releases | No version bump. No `CHANGELOG.md` entry: nothing is installable or user-facing yet. | Pass | Pass |
| Product constraints | On device only (no network, SDKs, or logging); the stubs can't strand the user; iPhone only; incremental (no signing, no features). | Pass | Pass |
| Architecture boundaries | Extensions are Swift only and don't link `CorkKit`, checked on every build; the report extension has no App Group. | Pass | Pass |
| CI and branch protection | `CI Pass` keeps its name and `needs` every job; one child job renamed (`CorkKit` → `Apple`); no new actions; one new pinned download. No `github-infra` change. | Pass | Pass |
| ADRs | ADR 0008 drafted as Proposed for the permanent identifiers. | — | Pass (Proposed) |

## Project Structure

### Documentation (this feature)

```text
specs/002-ios-app-project/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   ├── project.md
│   └── build-and-ci.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks (not created by this command)
```

### Source Code (repository root)

```text
apple/
├── project.yml                    # new: XcodeGen spec; generates apple/cork.xcodeproj (ignored)
├── CorkKit/                       # unchanged
├── cork/                          # new: app (placeholder, D2) + entitlements
├── CorkMonitor/                   # new: monitor stub, Info.plist, entitlements
├── CorkShieldConfiguration/       # new: shield configuration stub, Info.plist, entitlements
├── CorkShieldAction/              # new: shield action stub (.close), Info.plist, entitlements
└── CorkReport/                    # new: report stub (ExtensionKit), Info.plist, entitlements
scripts/
├── build-corkkit.sh               # changed: --probes flag; default without
├── test-corkkit.sh                # changed: stops clearly without a --probes build
├── install-xcodegen.sh            # new: pinned XcodeGen into target/tools/
├── build-app.sh                   # new: core (no probes) → generate → check → build → scan
└── check-app-bundle.sh            # new: symbol scan of a built cork.app
.github/workflows/ci.yml           # changed: corkkit → apple (Apple); CI Pass needs apple
docs/adr/0008-bundle-identifiers.md  # new, Proposed
```

**Structure Decision**: Apple code stays under `apple/`, beside `CorkKit`, as spec
001's plan anticipated. Each target has one folder named after it. `.gitignore`
already covers `*.xcodeproj/` and `target/`, so it doesn't change. Docs that change
(FR-012): `AGENTS.md` (current state, CI child jobs, Validate), `CONTRIBUTING.md`
(Checks), `README.md` (status), `docs/architecture.md` (targets, identifiers, App
Group membership), and `PROJECT-BRIEF.md` (open question 1 resolved, stage line).
Spec 001's artifacts stay as they are; this feature's contract records what changed.

## Complexity Tracking

No violations to justify.

## Architecture decisions

- [ADR 0008: Bundle identifiers and App Group](../../docs/adr/0008-bundle-identifiers.md)
  (Proposed): the five identifiers and `group.com.kafkade.cork` are permanent; the
  report extension stays out of the App Group. Accepted only when the maintainer
  says so; #3 is done only once it is.

## Data, security, and recovery design *(mandatory)*

- **Migrations and compatibility**: Nothing persisted. The identifiers become a
  compatibility boundary once #4 installs a build, which is why ADR 0008 makes them
  permanent.
- **Failure and interruption handling**: The stubs can't block: the monitor applies
  nothing and the shield action always closes, so no state can strand the user. If
  the core fails at launch, the placeholder shows a calm note and keeps running
  (ADR 0007). A failed `build-app.sh` leaves only ignored outputs, and the next run
  regenerates them.
- **Security boundaries**: No keys, secrets, or signing. Only the core version
  string crosses the Rust–Swift boundary. Entitlements are limited to Family Controls
  and the App Group (not on the report extension). The XcodeGen download is verified
  by SHA-256 before use.
- **Unchanged guarantees**: No network, analytics, or logging; `CorkKit`'s API and
  tests; `cork-core` and `cork-ffi` code; the `Markdown` and `Rust` jobs; the
  `CI Pass` name; Node and Rust pins.

## Verification *(mandatory)*

| Criterion | Command or procedure | Result | Evidence |
| --- | --- | --- | --- |
| FR-001 | `bash scripts/build-app.sh` generates `apple/cork.xcodeproj`; `git check-ignore apple/cork.xcodeproj` succeeds | Pass | `build-app.sh` generates `apple/cork.xcodeproj`; `git status --short --ignored` lists it only as ignored (`!!`) |
| FR-002 | `build-app.sh` succeeds; `cork.app/PlugIns/` has the three `app-extension`s and `cork.app/Extensions/` has `CorkReport.appex` | Pass | `PlugIns/` has `CorkMonitor`, `CorkShieldAction`, `CorkShieldConfiguration` `.appex`; `Extensions/` has `CorkReport.appex` (simulator and device builds) |
| FR-003 | `build-app.sh`'s settings and entitlements check passes against [data-model.md](data-model.md) | Pass | Settings check: five targets with their identifiers and exact entitlements; a wrong App Group on `CorkReport` makes it exit 1. Built `Info.plist`s report the same five identifiers. Signed entitlements are #4 |
| FR-004 | Same check: iOS 26.5, `TARGETED_DEVICE_FAMILY` 1, no Catalyst or Designed-for-iPad | Pass | Settings check: 26.5, `TARGETED_DEVICE_FAMILY` 1, Catalyst and Designed-for-iPad `NO` on all five; built app `UIDeviceFamily` [1]. XcodeGen's preset set "1,2" until a per-target setting group fixed it |
| FR-005 | `build-app.sh` symbol scan (no probe symbols, core present); quickstart §3 failing case; `test-corkkit.sh` after `--probes` passes | Pass | Bundle check passes after a `--probes` build; the hand-built probe app fails naming `uniffi_cork_ffi_fn_func_probe_error`/`_panic`; `CorkKit` tests pass after `--probes` (4 + 1) |
| FR-006 | `build-app.sh` symbol scan: no `uniffi_cork_ffi` or `7CorkKit` in any extension; review: no third-party code | Pass | Bundle check: no `uniffi_cork_ffi` or `7CorkKit` in any extension (simulator and device); a copy with `CorkKit` in an extension fails; no third-party code |
| FR-007 | Review of the four stub files against [contracts/project.md](contracts/project.md) | Pass | Review (T025): no App Group, store, logging, or network calls; the shield action only calls `completionHandler(.close)` |
| FR-008 | Quickstart §2 screenshot; review: no FamilyControls, ManagedSettings, or DeviceActivity calls in `apple/cork/` | Pass | Launch on "cork iPhone 17 Pro" (iOS 26.5) shows `cork` and `0.1.0`; no Screen Time calls in `apple/cork/` |
| FR-009 | `build-app.sh` on this Mac; review of the host guard (exit 2 off Apple Silicon macOS; can't run here); with a corrupted `target/tools` XcodeGen, `install-xcodegen.sh` replaces it or stops on the checksum (T014) | Pass | `build-app.sh` and `build-app.sh all` exit 0; a wrong checksum exits 1 and leaves nothing; an emptied binary is re-downloaded; host guard reviewed (exit 2; can't run on this Mac) |
| FR-010 | PR CI run: `Apple` and `CI Pass` pass; `grep -n "uses:" .github/workflows/ci.yml` shows only `actions/checkout` | Pass | Local sequence passed; on PR #62 `Markdown`, `Rust`, `Apple` (macos-26, Xcode 26.6), and `CI Pass` all passed ([Apple run](https://github.com/kafkade/cork/actions/runs/53019037860/job/164167371217)); only `actions/checkout` (3×) |
| FR-011 | `docs/adr/0008-bundle-identifiers.md` exists, Proposed until the maintainer accepts it | Pass | `docs/adr/0008-bundle-identifiers.md` matches the built identifiers; accepted 2026-12-31 |
| FR-012 | `npm run lint:markdown`; review of the listed docs | Pass | `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `docs/architecture.md`, `PROJECT-BRIEF.md` updated; `npm run lint:markdown` 0 issues in 44 files |
| FR-013 | `git grep -n -E "DEVELOPMENT_TEAM\|PROVISIONING_PROFILE\|CODE_SIGN_IDENTITY" apple/` finds nothing; build succeeds unsigned | Pass | `git grep` for `DEVELOPMENT_TEAM`, `PROVISIONING_PROFILE`, `CODE_SIGN_IDENTITY` in `apple/` finds nothing; builds run with `CODE_SIGNING_ALLOWED=NO` |
| SC-001 | Fresh copy without ignored files: `bash scripts/build-app.sh` (one command) | Pass | Copy of the tracked tree without ignored files: `bash scripts/build-app.sh` alone exit 0 in 44 s |
| SC-002 | Quickstart §2 on `cork iPhone 17 Pro` (iOS 26.5) | Pass | `simctl install` and `launch` on "cork iPhone 17 Pro" (iOS 26.5): running, screenshot shows `cork` and `0.1.0` (2026-12-31, Xcode 27.3) |
| SC-003 | Quickstart §3, clean and after a `--probes` build | Pass | As FR-005: zero probe symbols on a clean build and right after `build-corkkit.sh simulator --probes` |
| SC-004 | `build-app.sh` symbol scan, extension half | Pass | As FR-006 |
| SC-005 | `ci.yml` `needs: [markdown, rust, apple]`; a local build with a deliberate syntax error in an extension exits non-zero | Pass | `needs: [markdown, rust, apple]`; a syntax error in `MonitorExtension.swift` makes `build-app.sh` exit 65, which fails `Apple` and so `CI Pass`; hosted `Apple` and `CI Pass` passed on PR #62 ([run](https://github.com/kafkade/cork/actions/runs/53019037860/job/164167371217)) |
| SC-006 | `build-app.sh` settings check; `git status --short` after a build shows nothing generated | Pass | As FR-003 and FR-004; generated project, `target/`, and `CorkKit` outputs only appear as ignored |
| SC-007 | Maintainer accepts ADR 0008 | Pass | Accepted by the maintainer on 2026-12-31 |

## Revisions

- **2026-12-31, approved by the maintainer:** after `/speckit-analyze`: the
  settings check reads every target (`-alltargets`) and requires all five (R6,
  T013); FR-009 and its edge case say the build installs the pinned XcodeGen; the
  simulator edge case, the Xcode assumption (26.6 or later), and SC-003's probe
  criterion are reworded; the "core unavailable" wording is fixed; tasks add a
  contract review (T025) and a checksum failure check (T014), and US3 runs before
  US2. No scope, decision, or requirement changes.

## Approval

| Date | Gate | Decision |
| --- | --- | --- |
| 2026-12-31 | Plan | Accepted by the maintainer ("accept plan revision") |
| 2026-12-31 | Revision (post-analysis) | Approved by the maintainer ("apply") |
| 2026-12-31 | Implementation | Authorized by the maintainer (invoked `/speckit-implement`) |
| 2026-12-31 | ADR 0008 | Accepted by the maintainer |
