# Feature Specification: Rust core and Swift bridge

**Feature Branch**: none (Spec Kit's Git extension isn't installed; the maintainer creates branches)

**Created**: 2026-12-14

**Status**: Accepted

**Input**: Issue [#2](https://github.com/kafkade/cork/issues/2): "Rust workspace, UniFFI bindings, CorkKit, and CI"

This feature is a developer-facing boundary, so its users are contributors and its
requirements name the technologies [ADR 0003](../../docs/adr/0003-rust-core-boundary.md)
already fixes (Rust, UniFFI, Swift). That is a deliberate departure from Spec Kit's
"no implementation details" guidance: `AGENTS.md` and the accepted ADR win
(constitution, principle I). Choices the ADR leaves open are in **Decisions**.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Call the core from Swift (Priority: P1)

A contributor builds the Rust core, generates its Swift bindings, and calls a trivial
core function from Swift through `CorkKit`, getting the expected answer back.

**Why this priority**: Every later core feature (#10, #16, #17) depends on this round
trip. Without it nothing else in the core can reach the app.

**Independent Test**: Run the documented local commands on a fresh clone; a Swift
test calls the core through `CorkKit` on an iOS simulator and passes.

**Acceptance Scenarios**:

1. **Given** a fresh clone with the pinned toolchains installed, **When** the
   contributor runs the documented build command, **Then** the core builds and the
   Swift bindings and libraries are generated without manual steps.
2. **Given** generated bindings, **When** the `CorkKit` tests run on an iOS
   simulator, **Then** a call through the `CorkKit` actor returns the value the core
   computed.
3. **Given** the main actor, **When** Swift code calls the core through `CorkKit`,
   **Then** the call runs off the main actor, and concurrent calls are serialized.

---

### User Story 2 - CI guards the core and the bridge (Priority: P2)

A pull request that breaks Rust formatting, lints, or tests, or the `CorkKit` build
or tests, fails the required `CI Pass` check.

**Why this priority**: The core is where cork's easy-to-get-wrong logic will live;
it needs a guard before the first domain code lands.

**Independent Test**: The new CI jobs appear in `CI Pass`'s `needs`; a run where any
of them fails makes `CI Pass` fail.

**Acceptance Scenarios**:

1. **Given** a pull request, **When** CI runs, **Then** Rust formatting, lints with
   warnings denied, and tests run, and `CorkKit` builds unsigned and its tests run
   on an iOS simulator.
2. **Given** any of those jobs fails, **When** `CI Pass` evaluates, **Then** it
   fails, and its name is unchanged.
3. **Given** the workflow, **When** it installs tools, **Then** it uses only
   `actions/checkout` from the allowlist, and every downloaded tool has a pinned
   version and checksum.

---

### User Story 3 - Failures cross the boundary safely (Priority: P3)

When the core returns an error, Swift receives a typed error it can handle. When the
core panics, the panic never unwinds into Swift; the outcome is the one chosen in D2
and is covered by a test.

**Why this priority**: Unwinding across the boundary is undefined behaviour. Settling
the policy now keeps later features from inventing their own.

**Independent Test**: A test-only core function that returns an error, and one that
panics, are called from Swift; both produce the decided, documented outcome.

**Acceptance Scenarios**:

1. **Given** a core call that fails, **When** Swift awaits it through `CorkKit`,
   **Then** it throws a typed Swift error carrying the failure kind.
2. **Given** a core call that panics, **When** Swift calls it, **Then** the panic
   does not unwind across the boundary, and the outcome matches D2.

### Edge Cases

- A contributor on an Intel Mac or Linux: Rust checks still run; Apple builds state
  their requirements clearly and stop rather than half-building.
- Generated bindings out of date with the core: the build regenerates them, so a
  stale copy can't be compiled in.
- The core's version and the generated bindings disagree (UniFFI checksum mismatch):
  the call fails loudly at startup rather than misbehaving.
- Many calls queued on the `CorkKit` actor while one is slow: they run in order;
  none runs on the main actor.
- A panic during a call: no further core state is trusted after it (per D2).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The repository MUST contain a Cargo workspace whose core crate,
  `cork-core`, has no platform I/O (no files, network, clocks read implicitly, or
  Apple frameworks) and builds and tests on Linux and macOS.
- **FR-002**: The core MUST expose at least one trivial call (for example, its
  version) and one call that returns a typed error, reachable from Swift through
  UniFFI-generated bindings produced from a separate `cork-ffi` crate (D1);
  `cork-core` itself has no UniFFI dependency.
- **FR-003**: `CorkKit` MUST be a Swift package containing the bindings and one
  serial actor through which all core calls go, off the main actor. The Rust API
  stays synchronous.
- **FR-004**: Rust panics MUST NOT unwind across the boundary. A panic reaches
  Swift as an error from `CorkKit`, after which `CorkKit` refuses further core calls
  for the rest of the process (D2); a test covers it.
- **FR-005**: Bindings and libraries MUST be produced at build time by one
  documented command and MUST NOT be committed (D3), with the Rust toolchain and
  UniFFI versions pinned.
- **FR-006**: CI MUST run Rust formatting, lints with warnings denied, and tests,
  plus an unsigned `CorkKit` build with its tests on an iOS simulator, as child jobs
  of `CI Pass`: a Linux job for the Rust checks and a macOS job for `CorkKit`, both
  on every pull request (D5). The `CI Pass` name MUST NOT change.
- **FR-007**: CI MUST install tools through shell steps with pinned versions and
  checksums and MUST NOT add actions beyond the allowlist.
- **FR-008**: `CorkKit` MUST declare iOS only, with no macOS platform or Mac
  destinations (N-10); its tests run on an iOS simulator only, and the app build
  waits for #3 (D4).
- **FR-009**: `AGENTS.md` ("Validate"), `CONTRIBUTING.md`, and
  `docs/architecture.md` MUST describe the new layout and local commands.

### Key Entities

- **Core crate (`cork-core`)**: pure Rust domain logic; for now a version and an
  error-returning probe.
- **Bridge crate (`cork-ffi`, D1)**: a thin crate that exports `cork-core` through
  UniFFI; the generated Swift bindings come from it.
- **`CorkKit`**: the Swift package the app will link; owns the serial actor.
- **CI jobs**: Rust checks and the `CorkKit` simulator job, both required through
  `CI Pass`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On a fresh clone, a contributor reaches passing Rust and `CorkKit`
  tests with at most three documented commands after installing the pinned tools.
- **SC-002**: The Swift round-trip test, the typed-error test, and the panic test
  all pass locally and in CI.
- **SC-003**: A deliberately failing Rust or `CorkKit` check makes `CI Pass` fail,
  shown by the workflow's `needs` and one recorded failing run or local reproduction.
- **SC-004**: The workflow adds no actions, and every downloaded tool is pinned by
  version and checksum.
- **SC-005**: No core call runs on the main actor, shown by a test or an assertion.

## Assumptions

- Development uses Apple Silicon macOS with a pinned Xcode that includes the iOS 26.5
  simulator runtime (architecture minimum target).
- GitHub-hosted macOS runners are available for the public repository.
- The `CorkKit` and generated-file locations follow `docs/architecture.md`; the
  plan fixes exact paths.
- `docs/release-alpha.md` is a draft; the requirement IDs below are provisional
  until the maintainer accepts it.

## Traceability *(mandatory)*

- **Release requirements**: N-07 (core boundary) and N-10 (platform), provisional
  until [docs/release-alpha.md](../../docs/release-alpha.md) is accepted. #2 is a
  foundation for R-03, R-08, R-09, and R-11.
- **Issue**: [#2](https://github.com/kafkade/cork/issues/2)
- **Related ADRs**: [ADR 0003](../../docs/adr/0003-rust-core-boundary.md) (core
  boundary), [ADR 0001](../../docs/adr/0001-release-stages-and-roadmap.md) (ordering),
  [ADR 0002](../../docs/adr/0002-screen-time-api-only.md) (Apple frameworks stay in
  Swift)

## Current behavior and evidence *(mandatory)*

| Surface | Current behavior | Source |
| --- | --- | --- |
| Rust code | None: no `Cargo.toml`, crates, or toolchain file. `/target/` is already ignored. | repository root; `.gitignore` |
| Swift code | None: no `CorkKit` package or Xcode project. `*.xcodeproj/` is already ignored. | repository root; `.gitignore` |
| CI | Two jobs: `Markdown` and `CI Pass` (`needs: [markdown]`). | `.github/workflows/ci.yml` |
| Planned design | `CorkKit` (bindings plus a serial actor) and `cork-core` are planned, not built. | `docs/architecture.md` (Targets) |

## Data, security, and recovery *(mandatory)*

- **Persisted data and migrations**: Unchanged. Nothing is persisted; the policy
  snapshot arrives in #10 and history in #17.
- **Encryption, keys, and secrets**: Unchanged. No data or keys; CI needs no
  secrets and doesn't sign.
- **Interruption and recovery**: The only failure path is a core panic, handled per
  D2. Later features must not make **Stop all** depend on a healthy core; #10's
  spec owns that.
- **Privacy**: The core does no I/O and logs nothing. CI logs and artifacts contain
  no personal data.

## Out of scope

- The Xcode project, app target, extensions, App Group, and bundle identifiers (#3).
- Any domain logic: rules, sessions, schedules, Pomodoro, history (#10, #16, #17).
- Device builds and signing (#4).
- CI path routing and dependency policy (for example `cargo-deny`); revisit when the
  Apple job's cost matters.

## Decisions

### D1: Crate layout

- **Options**: A: one `cork-core` crate that also carries the UniFFI exports, as #2
  is worded. B: a pure `cork-core` plus a thin `cork-ffi` crate that exports it
  through UniFFI, as in rook.
- **Recommendation**: B. The core stays free of FFI types and its tests don't need
  the bindings toolchain; the cost is one small crate.
- **Status**: Decided 2026-12-14 (maintainer): B

### D2: Panic policy

- **Options**: A: UniFFI catches each panic and `CorkKit` surfaces it as an error,
  then treats the core as unusable for the rest of the process. B: `panic = "abort"`
  in release builds, so a panic ends the app. C: A in debug, B in release.
- **Recommendation**: A. No unwinding crosses the boundary, the app can still show
  calm copy and reach **Stop all**, and a test proves it. The plan verifies how the
  generated Swift reports a panic.
- **Status**: Decided 2026-12-14 (maintainer): A

### D3: Generated files in Git

- **Options**: A: generate bindings and static libraries at build time and ignore
  them, like the `.xcodeproj`. B: commit the generated Swift.
- **Recommendation**: A, as in rook. Generated code can't drift from the core;
  the cost is that a Swift-only contributor needs the Rust toolchain.
- **Status**: Decided 2026-12-14 (maintainer): A

### D4: How far the simulator build goes before #3

- **Options**: A: build and test `CorkKit` alone on an iOS simulator; the app build
  arrives with #3's project. B: wait for #3 and do both together. C: also allow
  macOS host tests for speed.
- **Recommendation**: A. It meets #2's "Done when" without creating #3's project;
  C conflicts with iPhone-only (N-10).
- **Status**: Decided 2026-12-14 (maintainer): A

### D5: CI layout

- **Options**: A: one macOS job for everything. B: a Linux job for Rust checks and a
  macOS job for `CorkKit`, both in `CI Pass`'s `needs`, running on every PR.
  C: B with path routing that skips them for documentation-only changes.
- **Recommendation**: B now. Linux is cheaper for Rust; routing (C) can follow when
  macOS minutes matter. The required check stays `CI Pass`, so github-infra needs no
  change.
- **Status**: Decided 2026-12-14 (maintainer): B

## Approval

| Date | Gate | Decision |
| --- | --- | --- |
| 2026-12-14 | Decisions D1–D5 | Maintainer chose D1: B, D2: A, D3: A, D4: A, D5: B |
| 2026-12-14 | Spec | Accepted by the maintainer |
