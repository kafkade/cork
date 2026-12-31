# Feature Specification: iPhone app project with four Screen Time extensions

**Feature Branch**: `002-ios-app-project`

**Created**: 2026-12-31

**Status**: Implemented

**Input**: Issue [#3](https://github.com/kafkade/cork/issues/3): "XcodeGen project with
the app, four Screen Time extensions, and the App Group"

Like spec 001, this feature is a developer-facing foundation, so its users are
contributors and its requirements name the technologies that `AGENTS.md`,
[docs/architecture.md](../../docs/architecture.md), and the accepted ADRs already fix
(XcodeGen, SwiftUI, the Screen Time frameworks, `CorkKit`). That departs from Spec
Kit's "no implementation details" guidance on purpose: `AGENTS.md` wins
(constitution, principle I). Choices left open are in **Decisions**.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Build the iPhone app and its extensions (Priority: P1)

A contributor on a fresh clone runs the documented commands, which generate the
Xcode project from `project.yml` and build the cork app with its four Screen Time
extensions, unsigned, for the iOS simulator. The app launches on the simulator.

**Why this priority**: Every Alpha feature (#4 device proof, the spikes, and the
features from #10 on) needs targets to put code in. The bundle identifiers fixed
here are permanent, and the distribution entitlement request (#5) depends on them.

**Independent Test**: On a fresh clone with the pinned tools, run the documented
commands; the app and all four extensions build without manual Xcode steps, and the
app launches on an iOS 26.5 simulator.

**Acceptance Scenarios**:

1. **Given** a fresh clone and the pinned tools, **When** the contributor runs the
   documented build command, **Then** the Xcode project is generated from
   `project.yml` and the app and its four extensions build unsigned for the iOS
   simulator.
2. **Given** the built app, **When** it is installed and launched on an iOS 26.5
   simulator, **Then** it opens to a placeholder screen with the display name
   `cork` (content per D2) and doesn't crash.
3. **Given** the generated project, **When** its targets are inspected, **Then**
   each has the bundle identifier from D1, the Family Controls capability, the App
   Group membership from D3, iOS 26.5 as its minimum, and iPhone as its only
   destination.
4. **Given** the repository after a build, **When** `git status` runs, **Then** the
   generated `.xcodeproj` and build products are ignored, not committed.

---

### User Story 2 - CI guards the app build (Priority: P2)

A pull request that breaks the project, the app, or an extension fails the required
`CI Pass` check.

**Why this priority**: From here on, most changes touch the app or an extension;
they need the same guard the core and `CorkKit` already have.

**Independent Test**: The job that builds the app is in `CI Pass`'s `needs`; a run
where the app build fails makes `CI Pass` fail.

**Acceptance Scenarios**:

1. **Given** a pull request, **When** CI runs, **Then** the project is generated and
   the app with its four extensions builds unsigned (destinations per D5), in a job
   covered by `CI Pass` (layout per D4).
2. **Given** that build fails, **When** `CI Pass` evaluates, **Then** it fails, and
   its name is unchanged.
3. **Given** the workflow, **When** it installs XcodeGen, **Then** it downloads a
   pinned version and verifies its checksum in a shell step, adding no actions.

---

### User Story 3 - Release-safe linking (Priority: P3)

The app links the core without its test-only `probes` exports, so no build of the
app can fail or panic on demand. No extension links the core at all.

**Why this priority**: A release build that exports `probe_panic` could disable the
core on purpose ([ADR 0007](../../docs/adr/0007-core-errors-and-panics.md); spec 001
research R6). Extensions stay small and Swift only
([ADR 0003](../../docs/adr/0003-rust-core-boundary.md), N-06).

**Independent Test**: Inspect the built app and extension binaries: the app has no
probe symbols, and no extension binary contains the core or `CorkKit`.

**Acceptance Scenarios**:

1. **Given** the app build, **When** its binary's symbols are listed, **Then** no
   `probe` export of `cork-ffi` is present, even if a `CorkKit` test build with
   `probes` ran earlier in the same checkout.
2. **Given** the `CorkKit` tests, **When** they run, **Then** they still build
   `cork-ffi` with `probes` and pass, unchanged.
3. **Given** each extension, **When** its linked libraries and symbols are listed,
   **Then** neither the core nor `CorkKit` appears.

### Edge Cases

- **Intel Mac or Linux:** the app build stops with a clear message, as the `CorkKit`
  build does; the Rust checks still run anywhere.
- **XcodeGen missing or a different version installed:** the build downloads and
  uses the pinned version, never one already on the system; if the download or its
  checksum check fails, it stops and names the pinned version.
- **Stale `CorkFFI.xcframework` with `probes`:** a previous `CorkKit` test build left
  one behind; the app build must not pick it up (US3, scenario 1).
- **Edited `.xcodeproj`:** a change made in Xcode is lost at the next generation;
  `project.yml` is the only source of truth, so a Mac destination added by hand
  can't survive.
- **No development team configured:** unsigned simulator builds still work; signing
  waits for #4.
- **Extensions invoked before any rule exists:** the system shouldn't call them in
  this feature, but if it does, each does nothing that could block the user: the
  monitor changes no store, the shield action closes the shield, the shield
  configuration uses the system default, and the report shows an empty view.
- **Simulator shared with other kafkade projects:** builds use a generic simulator
  destination and boot nothing; the launch check and the `CorkKit` tests use a
  dedicated simulator (`CORK_SIMULATOR` for the tests).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The repository MUST contain a `project.yml` from which XcodeGen
  generates the Xcode project; the `.xcodeproj` MUST NOT be committed (already
  ignored).
- **FR-002**: The project MUST define the `cork` app and four app extensions:
  DeviceActivityMonitor, ShieldConfiguration, ShieldAction, and
  DeviceActivityReport, all embedded in the app.
- **FR-003**: Every target MUST use the bundle identifiers in D1 and have the
  Family Controls capability (development). The App Group `group.com.kafkade.cork`
  MUST be on the targets chosen in D3.
- **FR-004**: Every target MUST have a minimum deployment target of iOS 26.5 and
  iPhone as its only device family, with no Mac Catalyst and no "Designed for
  iPhone/iPad" Mac destination (N-10).
- **FR-005**: The app MUST link `CorkKit` with `cork-ffi` built **without** the
  `probes` feature; the `CorkKit` tests MUST keep building it **with** `probes`. The
  app build MUST NOT reuse a `probes` build of `CorkFFI.xcframework`.
- **FR-006**: The extensions MUST be Swift only and MUST NOT link `CorkKit`, the
  core, or any third-party code (ADR 0003, N-06).
- **FR-007**: Each extension MUST be a minimal stub that can't strand the user: the
  monitor changes no ManagedSettings store, the shield action always responds by
  closing, the shield configuration returns the system default, and the report
  extension shows an empty view. None of them writes to the App Group, logs, or
  reads usage data outside the report extension (N-02).
- **FR-008**: The app MUST show a placeholder screen per D2, with the display name
  `cork` in lowercase. It MUST NOT request Screen Time authorization or apply any
  shield; that is #4.
- **FR-009**: One documented command MUST generate the project and build the app
  and its extensions unsigned for the iOS simulator. It MUST install the pinned
  XcodeGen itself, and MUST stop with a clear message on unsupported hosts or when
  the download or its checksum check fails.
- **FR-010**: CI MUST generate the project and build the app and its extensions
  unsigned for the destinations in D5, in a job covered by `CI Pass` (D4). It MUST
  install XcodeGen through a shell step pinned by version and checksum, add no
  actions, and keep the `CI Pass` name.
- **FR-011**: A new ADR (0008) MUST record the bundle identifiers and App Group as
  permanent; it stays Proposed until the maintainer accepts it.
- **FR-012**: `AGENTS.md` (current state, "Validate"), `CONTRIBUTING.md`,
  `README.md` (status), `docs/architecture.md` (targets and identifiers), and
  `PROJECT-BRIEF.md` (open question 1) MUST describe the project, the new command,
  and the decided identifiers.
- **FR-013**: Signing material, team identifiers, and provisioning profiles MUST NOT be
  committed; `project.yml` MUST build unsigned without one.

### Key Entities

- **App target (`cork`)**: the SwiftUI app; for now a placeholder that links
  `CorkKit`.
- **Extension targets**: monitor, shield configuration, shield action, and report;
  Swift-only stubs, each embedded in the app.
- **App Group (`group.com.kafkade.cork`)**: the shared container where the policy
  snapshot (#10) and pause requests (#15) will live; nothing is written to it in
  this feature.
- **Bundle identifiers**: permanent names for the app and each extension, recorded
  in ADR 0008.
- **Project definition (`project.yml`)**: the committed source of the generated
  Xcode project.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On a fresh clone with the pinned tools, a contributor builds the app
  and all four extensions with at most two documented commands and no manual Xcode
  steps.
- **SC-002**: The app launches on an iOS 26.5 simulator and shows the D2 placeholder,
  recorded with the command and simulator used.
- **SC-003**: Listing the symbols of every binary in the built app finds zero
  `cork-ffi` probe symbols (`uniffi_cork_ffi_…_probe_…`; a plain search for `probe`
  also matches Rust's standard library), both on a clean checkout and right after
  `scripts/build-corkkit.sh` built with `probes`.
- **SC-004**: None of the four extension binaries contains a core or `CorkKit`
  symbol.
- **SC-005**: A deliberately broken app or extension makes `CI Pass` fail, shown by
  the workflow's `needs` and one recorded failing run or local reproduction.
- **SC-006**: The generated project's targets report exactly the D1 identifiers, iOS
  26.5, iPhone only, and no Mac destination; `git status` shows no generated project
  or build products.
- **SC-007**: ADR 0008 is accepted by the maintainer.

## Assumptions

- Development uses Apple Silicon macOS with Xcode 26.6 or later (CI selects
  `/Applications/Xcode_26.6.app`) and the iOS 26.5 simulator runtime.
- XcodeGen is published as a downloadable release that CI can pin by version and
  checksum; the plan picks the version.
- Unsigned simulator builds accept the Family Controls and App Group entitlements
  without a provisioning profile; device signing and on-device behaviour are #4.
- The placeholder app needs no Screen Time authorization; the first-run flow is #4
  and #35.
- The app icon, accent colour, and brand copy are #20 (R-13); this feature only sets
  the lowercase display name.
- A privacy manifest and export-compliance keys are needed for TestFlight, not for
  the Alpha's development signing; they follow #5.

## Traceability *(mandatory)*

- **Release requirements**: N-10 (platform), and foundations for R-05 (custom shield,
  #13) and R-10 (usage report, #18), per [docs/release-alpha.md](../../docs/release-alpha.md).
  Also keeps N-02 (usage data boundary) and N-06 (small extensions).
- **Issue**: [#3](https://github.com/kafkade/cork/issues/3)
- **Related ADRs**: [ADR 0002](../../docs/adr/0002-screen-time-api-only.md) (Screen
  Time APIs only), [ADR 0003](../../docs/adr/0003-rust-core-boundary.md) (core
  boundary; extensions without Rust), [ADR 0004](../../docs/adr/0004-privacy-and-data.md)
  (privacy and data), [ADR 0007](../../docs/adr/0007-core-errors-and-panics.md)
  (errors and panics), and the new ADR 0008 (bundle identifiers)

## Current behavior and evidence *(mandatory)*

| Surface | Current behavior | Source |
| --- | --- | --- |
| Xcode project | None. `*.xcodeproj/` is already ignored. | repository root; `.gitignore` |
| Swift code | `CorkKit` only: the `CorkCore` actor and its tests, iOS 26.5 only. | `apple/CorkKit/Package.swift` |
| Core build | `scripts/build-corkkit.sh` always builds `cork-ffi` with `probes` and writes one `CorkFFI.xcframework` that `CorkKit` uses. | `scripts/build-corkkit.sh` (`FEATURES=probes`) |
| Probes | `probe_error` and `probe_panic` exist only with the `probes` feature; the `CorkKit` tests call them. | `crates/cork-ffi/src/lib.rs`; `apple/CorkKit/Tests/CorkKitTests/` |
| CI | `Markdown`, `Rust` (Linux), and `CorkKit` (macOS: build with `probes`, simulator tests) in `CI Pass`'s `needs`; nothing installs XcodeGen. | `.github/workflows/ci.yml` |
| Planned design | Five targets, one App Group, XcodeGen, iOS 26.5; identifiers undecided until D1. | `docs/architecture.md` (Targets); `PROJECT-BRIEF.md` (open question 1) |

## Data, security, and recovery *(mandatory)*

- **Persisted data and migrations**: Unchanged. The App Group container exists but
  nothing is written to it; the policy snapshot is #10 and history is #17.
- **Encryption, keys, and secrets**: Unchanged. No data or keys. CI and local builds
  are unsigned and need no secrets; no team identifier or profile is committed.
- **Interruption and recovery**: No shields, schedules, or stores are created, so
  nothing can strand the user. The extension stubs can't block anything (FR-007).
  **Stop all** arrives with #4 and #10.
- **Privacy**: No network access, logging, analytics, or third-party code. The report
  extension shows nothing and exports nothing (N-02).

## Out of scope

- Signing, a development team, provisioning, and running on a device (#4).
- Screen Time authorization, groups, shields, schedules, and **Stop all** (#4, #10
  onward).
- The custom shield's design (#13) and the usage report's content (#18).
- App icon, accent colour, and brand copy (#20).
- The distribution entitlement request, TestFlight, privacy manifest, and export
  compliance (#5, 1.0).
- Live Activities and widgets (their own issues, with their own identifiers).
- Mac destinations or a Mac app (a later stage).

## Decisions

### D1: Bundle identifiers and App Group

- **Options**: A: the set proposed in #3, following toku and ldgr: app
  `com.kafkade.cork`; extensions `com.kafkade.cork.monitor`,
  `com.kafkade.cork.shield`, `com.kafkade.cork.shield-action`,
  `com.kafkade.cork.report`; App Group `group.com.kafkade.cork`. B: other names.
- **Recommendation**: A.
- **Status**: Decided 2026-12-31 (maintainer): A

### D2: What the placeholder app shows

- **Options**: A: a static screen with the name only, not linking `CorkKit` yet.
  B: the name plus the core's version read through `CorkKit` once at launch.
- **Recommendation**: B. Calling the core proves the app links a probe-free core on
  the simulator, so SC-003 checks a real link rather than one the linker could strip.
  Cost: the app build needs the Rust toolchain from the start, which #4 needs anyway.
- **Status**: Decided 2026-12-31 (maintainer): B (the name plus the core's version)

### D3: Which targets join the App Group

- **Options**: A: the app and all four extensions. B: the app, monitor, shield
  configuration, and shield action; not the report extension.
- **Recommendation**: B. The report extension is the only target that sees usage
  data, and it needs nothing from the shared container; leaving it out makes the
  usage data boundary (N-02) structural rather than a rule. Cost: adding it later,
  if a need appears, is an entitlement change in a later spec.
- **Status**: Decided 2026-12-31 (maintainer): B (not the report extension)

### D4: CI layout for the app build

- **Options**: A: a new macOS job (for example `App`) in `CI Pass`'s `needs`.
  B: extend the existing macOS job, renamed `Apple`, to run the `CorkKit` tests and
  then build the app.
- **Recommendation**: B. One macOS runner sets up Xcode and Rust once and reuses the
  compiled dependencies; macOS minutes cost the most. Cost: the job runs longer and
  a failure names the job, not the step. Either way `CI Pass` keeps its name, so
  `kafkade/github-infra` needs no change.
- **Status**: Decided 2026-12-31 (maintainer): B (one macOS job, renamed `Apple`)

### D5: CI build destinations

- **Options**: A: iOS simulator only. B: the simulator plus an unsigned generic iOS
  device build.
- **Recommendation**: B. #4 installs on a device next; a device-architecture build
  catches device-only compile and link problems (the `aarch64-apple-ios` core, the
  extensions' entitlements) before then. Cost: one more Rust target and build in
  CI.
- **Status**: Decided 2026-12-31 (maintainer): B (simulator plus an unsigned device build)

## Approval

| Date | Gate | Decision |
| --- | --- | --- |
| 2026-12-31 | Decision D1 | Maintainer chose D1: A (the proposed bundle identifiers) |
| 2026-12-31 | Decisions D2–D5 | Maintainer chose the recommendations: D2: B, D3: B, D4: B, D5: B |
| 2026-12-31 | Spec | Accepted by the maintainer, who moved to planning ("go with your recommendations and /speckit-plan") |
| 2026-12-31 | Implemented | Merged in #62; ADR 0008 accepted by the maintainer |
