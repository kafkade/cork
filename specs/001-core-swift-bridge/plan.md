# Implementation Plan: Rust core and Swift bridge

**Branch**: none (the maintainer creates branches) | **Date**: 2026-12-14 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-core-swift-bridge/spec.md` (Accepted 2026-12-14)

**Status**: Accepted 2026-12-14. Implementation authorized 2026-12-14.

## Summary

Create cork's Rust workspace and its Swift boundary for issue
[#2](https://github.com/kafkade/cork/issues/2): a pure `cork-core` crate, a thin
`cork-ffi` crate that exports it through UniFFI (D1), and an iOS-only `CorkKit`
Swift package with one serial actor (D4). Every export returns `Result`, so a panic
reaches Swift as an error and `CorkKit` then refuses further core calls (D2,
[research R1](research.md#r1-how-uniffi-reports-a-rust-panic-to-swift)). Bindings and
libraries are generated at build time and ignored (D3). CI gains a Linux `Rust` job
and a macOS `CorkKit` job under the unchanged `CI Pass` (D5).

## Technical Context

**Language/Version**: Rust 1.100.1 (edition 2024, via `rust-toolchain.toml`); Swift 6
language mode, Swift tools 6.0

**Primary Dependencies**: UniFFI 0.33.0 (proc-macro scaffolding, in-repo bindgen
binary); `thiserror` 2 for `CoreError`

**Storage**: N/A (nothing persisted)

**Testing**: `cargo test`; XCTest through `xcodebuild test` on an iOS 26.5 simulator

**Target Platform**: iOS 26.5+ (iPhone only); Rust checks also on Linux

**Project Type**: Rust library workspace plus a Swift package consumed by the future
app (#3)

**Performance Goals**: N/A for this feature; core calls are trivial

**Constraints**: `cork-core` has no platform I/O; Swift calls go off the main actor;
no panic unwinds into Swift; extensions never link the core (ADR 0003); no macOS
platform in `CorkKit` (N-10); CI uses only `actions/checkout`

**Scale/Scope**: two crates, one Swift package, three scripts, two CI jobs

No item needed clarification; [research.md](research.md) records the version,
packaging, and test choices.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Pre-research | Post-design |
| --- | --- | --- | --- |
| I. AGENTS.md governs | The spec's departure from "no implementation details" is recorded; nothing here contradicts AGENTS.md. | Pass | Pass |
| II. Product truth and scope | Traces to N-07, N-10 (provisional: `docs/release-alpha.md` is a draft) and ADRs 0001–0003. | Pass, with provisional IDs | Pass, with provisional IDs |
| III. Approval gates | Spec accepted 2026-12-14; this plan awaits acceptance; implementation is not authorized. | Pass | Pass |
| IV. Evidence over claims | Every FR and SC has a command below; device-only and push-only checks are marked. | Pass | Pass |
| V. Git and tracker boundaries | All changes uncommitted; no branches, PRs, or issue edits. | Pass | Pass |
| VI. Specs are not releases | No version bump; no `CHANGELOG.md` entry, since nothing is user-facing. | Pass | Pass |
| Product constraints | No network, SDKs, or data; incremental (no Xcode project, which is #3); no secrets in CI. | Pass | Pass |
| Architecture boundaries | Core has no I/O and doesn't depend on UniFFI; only the app will link `CorkKit`; extensions don't. | Pass | Pass |
| CI and branch protection | `CI Pass` keeps its name and `needs` every job; no new actions; Node pins untouched. | Pass | Pass |
| ADRs | One lasting trade-off recorded as ADR 0007, accepted 2026-12-14. | — | Pass |

## Project Structure

### Documentation (this feature)

```text
specs/001-core-swift-bridge/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   ├── core-ffi.md
│   ├── corkkit.md
│   └── build-and-ci.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks (not created by this command)
```

### Source Code (repository root)

```text
Cargo.toml                       # workspace: members, shared deps, release profile
Cargo.lock                       # committed
rust-toolchain.toml              # 1.100.1, rustfmt, clippy, iOS targets
crates/
├── cork-core/                   # pure domain logic; no uniffi, no I/O
│   └── src/lib.rs               # version(); CoreError
└── cork-ffi/                    # UniFFI exports only
    ├── Cargo.toml               # staticlib + cdylib + rlib; features: bindgen, probes
    ├── uniffi.toml              # Swift module CorkKit, FFI module CorkFFI
    └── src/
        ├── lib.rs               # setup_scaffolding!, core_version, probes
        └── bin/uniffi-bindgen.rs
apple/
└── CorkKit/
    ├── Package.swift            # iOS 26.5 only; binaryTarget CorkFFI.xcframework
    ├── Sources/CorkKit/
    │   ├── CorkCore.swift       # actor, CorkError, panic latch
    │   └── Generated/           # ignored, generated
    ├── CorkFFI.xcframework/     # ignored, generated
    └── Tests/CorkKitTests/
        └── CorkCoreTests.swift
scripts/
├── check-rust.sh
├── build-corkkit.sh
└── test-corkkit.sh
.github/workflows/ci.yml         # + rust, corkkit; CI Pass needs all
.gitignore                       # + generated CorkKit paths, .build, .swiftpm
```

**Structure Decision**: Rust at the root in `crates/` and Apple code under `apple/`,
so #3 adds `apple/project.yml` beside `CorkKit` without moving anything. Docs that
change: `AGENTS.md` (Validate; CI paragraph), `CONTRIBUTING.md` (Checks),
`docs/architecture.md` (paths and the panic rule).

## Complexity Tracking

No violations to justify.

## Architecture decisions

- [ADR 0007: Errors and panics at the core boundary](../../docs/adr/0007-core-errors-and-panics.md)
  (Accepted 2026-12-14): every export returns `Result`; a panic makes the core
  unavailable for the rest of the process; release builds keep `panic = "unwind"`.

## Data, security, and recovery design *(mandatory)*

- **Migrations and compatibility**: Unchanged; nothing persisted. Bindings are
  regenerated on every build, and UniFFI's checksum check stops a mismatched pair at
  first use.
- **Failure and interruption handling**: A core error throws `CorkError.core(_)` and
  leaves state unchanged. A panic is caught by UniFFI, thrown as
  `CorkError.coreUnavailable`, and latches the core off for the process
  ([data model](data-model.md#corkcore-state-swift-actor)); the app keeps running.
  A failing build script leaves earlier generated output in place, but the next
  build replaces it.
- **Security boundaries**: No keys or secrets. Only `String` and `CoreError` cross
  the language boundary; error reasons and panic messages carry no user data and are
  not logged. CI uses no secrets and doesn't sign.
- **Unchanged guarantees**: No network or data collection; extensions don't link
  the core; the `Markdown` job and `CI Pass` name; Node pins.

## Verification *(mandatory)*

| Criterion | Command or procedure | Result | Evidence |
| --- | --- | --- | --- |
| FR-001 | `bash scripts/check-rust.sh` on Linux (CI `Rust`) and macOS; `cargo tree -p cork-core` shows no `uniffi` and no I/O crates | Pass | `check-rust.sh` exit 0 on macOS; `cargo tree -p cork-core` has 0 `uniffi` lines; CI `Rust` job on Linux passed on PR #29 ([run](https://github.com/kafkade/cork/actions/runs/49239054179)) |
| FR-002 | `CorkCoreTests` version round trip and typed error (`bash scripts/test-corkkit.sh`) | Pass | `testVersionRoundTrip`, `testCoreErrorsArriveTyped` passed on iOS 26.5 simulator (2026-12-14, Xcode 27.2, macOS arm64) |
| FR-003 | Review `CorkCore.swift`: one non-main actor, synchronous core calls; tests "off the main actor" and "serialized calls" | Pass | `CorkCore` is a non-main actor calling synchronously; `testCallsRunOffTheMainActor`, `testConcurrentCallsAreSerialized` (max overlap 1 across 50 calls) passed |
| FR-004 | `CorkCoreTests` "panic disables the core"; `Cargo.toml` release profile has no `panic = "abort"` | Pass | `testPanicMakesTheCoreUnavailable` passed; it fails when the latch is removed (mutation check); `Cargo.toml` release profile has no `panic` key |
| FR-005 | `bash scripts/build-corkkit.sh simulator` on a clean clone, then `git status --short` shows no generated files | Pass | `build-corkkit.sh simulator` on a fresh copy, then `git status --short --ignored` shows `Generated/`, `CorkFFI.xcframework/`, `target/` only as ignored |
| FR-006 | CI run on the PR: `Rust`, `CorkKit`, and `CI Pass` pass; `needs: [markdown, rust, corkkit]` | Pass | PR #29 CI: `Markdown`, `Rust`, `CorkKit` (macos-26, Xcode 26.6), and `CI Pass` all passed ([run](https://github.com/kafkade/cork/actions/runs/49239054179)) |
| FR-007 | `grep -n "uses:" .github/workflows/ci.yml` shows only `actions/checkout` at its pinned SHA; no download steps added | Pass | `grep uses:` shows only `actions/checkout@3d3c42e…` (3×); no new download steps |
| FR-008 | `Package.swift` declares only `.iOS("26.5")`; no macOS destination | Pass | `Package.swift` `platforms: [.iOS("26.5")]` only |
| FR-009 | `npm run lint:markdown`; review of `AGENTS.md`, `CONTRIBUTING.md`, `docs/architecture.md` | Pass | `AGENTS.md` (Current state, CI, Validate), `CONTRIBUTING.md` (Checks), `docs/architecture.md` (Targets, Core boundary) updated; `npm run lint:markdown` 0 issues |
| SC-001 | Fresh clone: `check-rust.sh`, `build-corkkit.sh`, `test-corkkit.sh` (three commands) | Pass | Fresh copy without generated files: `check-rust.sh`, `build-corkkit.sh simulator`, `test-corkkit.sh` all succeeded (2026-12-14, Xcode 27.2, macOS arm64) |
| SC-002 | Same as FR-002 and FR-004, locally and in CI | Pass | Five Swift tests pass in two passes and the Rust probe tests pass, locally and in PR #29's `Rust` and `CorkKit` jobs ([run](https://github.com/kafkade/cork/actions/runs/49239054179)) |
| SC-003 | `needs` and result check in `ci.yml`; maintainer pushes a throwaway failing commit (agents can't push) | Pass (local simulation); push check pending | `CI Pass` step run locally: all `success` exits 0; `failure`, `skipped`, `cancelled`, or empty exits 1. The hosted check, a throwaway failing push by the maintainer, is tracked in [#30](https://github.com/kafkade/cork/issues/30) |
| SC-004 | Same as FR-007 | Pass | Same as FR-007 |
| SC-005 | `CorkCoreTests` "off the main actor" | Pass | `testCallsRunOffTheMainActor` passed |

## Revisions

- **2026-12-14, proposed (awaiting the maintainer):** UniFFI 0.33.0 declares
  `UniffiInternalError` `fileprivate`, so `CorkKit` can't match `.rustPanic` by name.
  `CorkCore.call` maps every error that isn't a `CoreError` to
  `CorkError.coreUnavailable` and sets the latch. That covers panics, as
  [contracts/corkkit.md](contracts/corkkit.md) requires, and also UniFFI's other
  internal failures (for example buffer errors), which are equally untrustworthy.
  If accepted, the contract's "A panic (`UniffiInternalError.rustPanic`)" bullet
  should read "A panic or any other UniFFI internal error".

## Approval

| Date | Gate | Decision |
| --- | --- | --- |
| 2026-12-14 | Plan | Accepted by the maintainer |
| 2026-12-14 | ADR 0007 | Accepted by the maintainer |
| 2026-12-14 | Implementation | Authorized by the maintainer (invoked `/speckit-implement`) |
