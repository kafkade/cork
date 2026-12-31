---

description: "Task list for the iPhone app project with four Screen Time extensions"
---

# Tasks: iPhone app project with four Screen Time extensions

**Input**: Design documents from `specs/002-ios-app-project/`

**Prerequisites**: [plan.md](plan.md) (accepted 2026-12-31), [spec.md](spec.md)
(accepted 2026-12-31), [research.md](research.md), [data-model.md](data-model.md),
[contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: The spec asks for no new unit tests (the stubs have no logic beyond
`.close`). Checks are built into the scripts (`build-app.sh`, `check-app-bundle.sh`)
and run on every build; `CorkKit`'s existing tests must keep passing.

**Organization**: Tasks are grouped by user story so each can be built and checked
on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Paths are from the repository root; Apple code lives under `apple/`, scripts
  under `scripts/` ([plan, Project Structure](plan.md#project-structure))

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: The pinned build tool every later task uses

- [x] T001 Create `scripts/install-xcodegen.sh` per [contracts/build-and-ci.md](contracts/build-and-ci.md) (`install-xcodegen.sh` row) and [research R1](research.md#r1-xcodegen-version-and-how-its-installed): version `2.49.1`, SHA-256 `85a9fc411a8d0c1679093b9cd56f6cc4d6b360758eb8a0819cc730e10730f63b`, unpack to `target/tools/xcodegen-2.49.1/`, reuse a verified copy, print the binary path, `set -euo pipefail`, and fail with a clear message on a checksum mismatch or a non-macOS host (verified 2026-12-31: downloads 2.49.1 and prints its path; reuses a verified copy; replaces an emptied binary)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Make the release-safe core build the default, which the app build
relies on ([research R2](research.md#r2-keeping-probes-out-of-the-app))

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T002 Change `scripts/build-corkkit.sh` to accept `[simulator|all] [--probes]` in either order and build `cork-ffi` without features unless `--probes` is given; update its header and usage message, and the `FEATURES` comment, per [data-model.md](data-model.md) (Core build flavours, `Flavour.cork-ffi features`) (verified 2026-12-31: default build reports "app" flavour with 0 probe references; `bogus` argument exits 2 with usage)
- [x] T003 [P] Change `scripts/test-corkkit.sh` to stop before testing, with "run `bash scripts/build-corkkit.sh simulator --probes` first", when `apple/CorkKit/Sources/CorkKit/Generated/CorkKit.swift` doesn't define `probePanic`; update its header comment (verified 2026-12-31: without probes, exits 2 with the build-corkkit message)
- [x] T004 Verify the foundation: `bash scripts/build-corkkit.sh simulator --probes && CORK_SIMULATOR="cork iPhone 17 Pro" bash scripts/test-corkkit.sh` passes, and after `bash scripts/build-corkkit.sh simulator`, `test-corkkit.sh` stops with the message from T003 (verified 2026-12-31: `--probes` build then test-corkkit.sh on "cork iPhone 17 Pro" (iOS 26.5): TEST SUCCEEDED, 4 + 1 tests passed; default build then test-corkkit.sh exits 2)

**Checkpoint**: The default core build has no probes; the `CorkKit` tests still pass with `--probes`

---

## Phase 3: User Story 1 - Build the iPhone app and its extensions (Priority: P1) 🎯 MVP

**Goal**: One command generates the project and builds the app with its four
extension stubs, unsigned, for the simulator; the app launches and shows the D2
placeholder.

**Independent Test**: `bash scripts/build-app.sh` exits 0 on a fresh copy, and
[quickstart §2](quickstart.md#2-launch-on-the-simulator-sc-002) shows `cork` and
`0.1.0` on the `cork iPhone 17 Pro` simulator.

### Implementation for User Story 1

- [x] T005 [P] [US1] Create `apple/cork/CorkApp.swift` per [contracts/project.md](contracts/project.md) (The app) and [data-model.md](data-model.md) (`Placeholder app state.Loading`, `.Ready`, `.Core unavailable`): a `@main` SwiftUI app whose one view shows `cork` and the version from `CorkCore().version()`, or the `Core unavailable` text from [data-model.md](data-model.md) if it throws; no logging, no Screen Time APIs (verified 2026-12-31: builds; shows `cork` and `0.1.0` on the simulator)
- [x] T006 [P] [US1] Create `apple/CorkMonitor/MonitorExtension.swift` (`final class MonitorExtension: DeviceActivityMonitor` with no overrides) and `apple/CorkMonitor/Info.plist` with only the `NSExtension` keys from [contracts/project.md](contracts/project.md) (Extension keys, `CorkMonitor`) (verified 2026-12-31: `plutil -lint` ok; built into `PlugIns/`)
- [x] T007 [P] [US1] Create `apple/CorkShieldConfiguration/ShieldConfigurationExtension.swift` (`final class ShieldConfigurationExtension: ShieldConfigurationDataSource` with no overrides) and `apple/CorkShieldConfiguration/Info.plist` with its `NSExtension` keys from [contracts/project.md](contracts/project.md) (verified 2026-12-31: `plutil -lint` ok; built into `PlugIns/`)
- [x] T008 [P] [US1] Create `apple/CorkShieldAction/ShieldActionExtension.swift` (`final class ShieldActionExtension: ShieldActionDelegate` answering `completionHandler(.close)` for application, web domain, and category tokens) and `apple/CorkShieldAction/Info.plist` with its `NSExtension` keys from [contracts/project.md](contracts/project.md) (verified 2026-12-31: `plutil -lint` ok; built into `PlugIns/`)
- [x] T009 [P] [US1] Create `apple/CorkReport/ReportExtension.swift` (`@main` `DeviceActivityReportExtension` with one `nonisolated` scene showing `EmptyView`, [research R4](research.md#r4-extension-targets-and-their-entry-points)) and `apple/CorkReport/Info.plist` with only `EXAppExtensionAttributes.EXExtensionPointIdentifier` from [contracts/project.md](contracts/project.md) (verified 2026-12-31: `plutil -lint` ok; built into `Extensions/`; also imports ExtensionKit, which `@main` needs without a warning)
- [x] T010 [P] [US1] Create the five entitlements files `apple/cork/cork.entitlements`, `apple/CorkMonitor/CorkMonitor.entitlements`, `apple/CorkShieldConfiguration/CorkShieldConfiguration.entitlements`, `apple/CorkShieldAction/CorkShieldAction.entitlements`, `apple/CorkReport/CorkReport.entitlements` per [data-model.md](data-model.md) (`Entitlements.com.apple.developer.family-controls`, `Entitlements.com.apple.security.application-groups`; `CorkReport` has no App Group, D3) (verified 2026-12-31: five files pass `plutil -lint` and the settings check)
- [x] T011 [US1] Create `apple/project.yml` per [contracts/project.md](contracts/project.md) (`project.yml`): project `cork`, package `CorkKit` at `CorkKit`, the five targets per [data-model.md](data-model.md) (`Targets.Target`, `Targets.Kind`, `Targets.Source folder`, `Targets.Bundle identifier`), with the XcodeGen types from [research R4](research.md#r4-extension-targets-and-their-entry-points), `INFOPLIST_FILE`s, and `CODE_SIGN_ENTITLEMENTS`; shared settings per [data-model.md](data-model.md) (`Build settings.IPHONEOS_DEPLOYMENT_TARGET`, `.TARGETED_DEVICE_FAMILY`, `.SUPPORTS_MACCATALYST`, `.SUPPORTS_MAC_DESIGNED_FOR_IPHONE_IPAD`, `.EXCLUDED_ARCHS[sdk=iphonesimulator*]`, `.SWIFT_VERSION`, `.MARKETING_VERSION`, `.CURRENT_PROJECT_VERSION`); `GENERATE_INFOPLIST_FILE: YES`; display name `cork` per [data-model.md](data-model.md) (Targets rules, display name); no team or signing settings (FR-013) (depends on T005–T010) (verified 2026-12-31: generates; XcodeGen's iOS preset sets `TARGETED_DEVICE_FAMILY` "1,2" per target, so iPhone-only is a setting group applied to every target)
- [x] T012 [US1] Create `scripts/build-app.sh [simulator|all]` per [contracts/build-and-ci.md](contracts/build-and-ci.md) (`build-app.sh`, steps 1–5 and 7): host check (exit 2), `install-xcodegen.sh`, `build-corkkit.sh <mode>` without `--probes`, `xcodegen generate --spec apple/project.yml`, then `xcodebuild` scheme `cork`, Release, `CODE_SIGNING_ALLOWED=NO`, derived data `target/app/`, for the simulator and, with `all`, `generic/platform=iOS`; print each `cork.app` path (depends on T001, T002, T011) (verified 2026-12-31: `bash scripts/build-app.sh all` exit 0, no warnings; both `cork.app` paths printed)
- [x] T013 [US1] Add the settings and entitlements check (step 4) to `scripts/build-app.sh` per [research R6](research.md#r6-checking-identifiers-destinations-and-entitlements): from `xcodebuild -project apple/cork.xcodeproj -alltargets -sdk iphonesimulator -showBuildSettings -json`, fail unless exactly the five targets in [data-model.md](data-model.md) (`Targets.Target`) appear and each matches [data-model.md](data-model.md) (`Targets.Bundle identifier`, `Build settings.IPHONEOS_DEPLOYMENT_TARGET`, `.TARGETED_DEVICE_FAMILY`, `.SUPPORTS_MACCATALYST`, `.SUPPORTS_MAC_DESIGNED_FOR_IPHONE_IPAD`), and fail unless each entitlements file matches `Entitlements.*` exactly (checked with `plutil`) (verified 2026-12-31: passes for all five targets; with the app's entitlements copied onto `CorkReport` it exits 1 naming the extra App Group)
- [x] T014 [US1] Verify US1: `bash scripts/build-app.sh` and `bash scripts/build-app.sh all` exit 0; `cork.app/PlugIns/` has the three `.appex` and `cork.app/Extensions/` has `CorkReport.appex`; run [quickstart §2](quickstart.md#2-launch-on-the-simulator-sc-002) and keep the screenshot outside the repository; `git status --short` shows nothing generated; then, as a failure check, replace `target/tools/xcodegen-2.49.1/xcodegen/bin/xcodegen` with an empty file and confirm `scripts/install-xcodegen.sh` re-verifies and replaces it or stops with a checksum message, then rerun to restore (FR-001–FR-004, FR-008, FR-009, SC-001, SC-002, SC-006) (verified 2026-12-31: `build-app.sh` and `build-app.sh all` exit 0; three `.appex` in `PlugIns/`, `CorkReport.appex` in `Extensions/`; display name `cork`, `UIDeviceFamily` [1]; launched on "cork iPhone 17 Pro" (iOS 26.5) showing `cork` and `0.1.0`; generated files only appear as ignored; an emptied XcodeGen binary is re-downloaded, and a wrong checksum exits 1 and leaves nothing behind)

**Checkpoint**: The app and its extensions build and launch locally

---

## Phase 4: User Story 3 - Release-safe linking (Priority: P3)

**Goal**: Every build proves the app has no probe exports and no extension
contains the core or `CorkKit`.

**Independent Test**: [quickstart §3](quickstart.md#3-a-stale-probe-build-cant-reach-the-app-sc-003):
`build-app.sh` passes right after a `--probes` build, and `check-app-bundle.sh`
fails on an app built by hand against a `--probes` core.

### Implementation for User Story 3

- [x] T015 [US3] Create `scripts/check-app-bundle.sh <path/to/cork.app>` per [research R3](research.md#r3-proving-no-probes-and-no-core-in-the-extensions): scan every Mach-O file in the bundle with `nm -a`; fail, naming the symbols, on any `uniffi_cork_ffi_(fn|checksum)_func_probe_` symbol, on any `uniffi_cork_ffi` or `7CorkKit` symbol in a binary under `PlugIns/` or `Extensions/`, or if the app has no `uniffi_cork_ffi_fn_func_core_version`; consistent with [data-model.md](data-model.md) (`Targets.Links CorkKit`) (verified 2026-12-31: passes on the real app; exits 1 on a probe app, on an extension carrying `CorkKit`, and on an app without the core)
- [x] T016 [US3] Call `check-app-bundle.sh` from `scripts/build-app.sh` on each built `cork.app` (step 6 in [contracts/build-and-ci.md](contracts/build-and-ci.md)) (depends on T012, T015) (verified 2026-12-31: `build-app.sh` prints "Bundle check passed" for each built app)
- [x] T017 [US3] Verify US3: [quickstart §3](quickstart.md#3-a-stale-probe-build-cant-reach-the-app-sc-003) in both halves (pass after a `--probes` build; non-zero exit naming probe symbols on the hand-built probe app, then remove `target/app-probes`), and [quickstart §4](quickstart.md#4-the-corkkit-tests-still-use-the-probes) (FR-005, FR-006, SC-003, SC-004) (verified 2026-12-31: `build-corkkit.sh simulator --probes` then `build-app.sh` exit 0 with the bundle check passing; the hand-built probe app fails naming `uniffi_cork_ffi_fn_func_probe_error`/`_panic` and their checksums; quickstart §4 passed in T004)

**Checkpoint**: Every local build proves release-safe linking

---

## Phase 5: User Story 2 - CI guards the app build (Priority: P2)

**Goal**: Every pull request runs the `CorkKit` tests and builds the app for the
simulator and an unsigned device in the `Apple` job, which `CI Pass` needs.

**Independent Test**: The `Apple` job is in `CI Pass`'s `needs`, and a local build
with a deliberate syntax error in an extension exits non-zero.

### Implementation for User Story 2

- [x] T018 [US2] Change `.github/workflows/ci.yml` per [contracts/build-and-ci.md](contracts/build-and-ci.md) (CI jobs): rename job `corkkit` to `apple` with name `Apple` and `timeout-minutes: 60`; steps checkout, show toolchains, `bash scripts/build-corkkit.sh simulator --probes`, `bash scripts/test-corkkit.sh`, `bash scripts/build-app.sh all`; `ci-pass` `needs: [markdown, rust, apple]`; no new actions; `CI Pass` name unchanged (verified 2026-12-31: job `apple` (Apple, 60 minutes) runs `build-corkkit.sh simulator --probes`, `test-corkkit.sh`, `build-app.sh all`; `ci-pass` needs `[markdown, rust, apple]`; YAML parses)
- [x] T019 [US2] Verify US2: `grep -n "uses:" .github/workflows/ci.yml` lists only `actions/checkout` at its pinned SHA; with a deliberate syntax error in `apple/CorkMonitor/MonitorExtension.swift`, `bash scripts/build-app.sh` exits non-zero (then revert it); the hosted run is recorded once the maintainer pushes (FR-010, SC-005) (verified 2026-12-31 locally: `grep uses:` shows only `actions/checkout@3d3c42e…` (3×); a syntax error in `MonitorExtension.swift` makes `build-app.sh` exit 65 (reverted). Hosted run on PR #62: `Apple` and `CI Pass` passed on Xcode 26.6)

**Checkpoint**: All three stories work, and CI runs them on every pull request

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation that FR-012 requires, and the ADR

- [x] T020 [P] Update `AGENTS.md`: Current state (the Xcode project exists; the app is a placeholder), CI paragraph (child jobs `Markdown`, `Rust`, `Apple`; `Apple` installs XcodeGen pinned in `scripts/install-xcodegen.sh`), and Validate (`build-corkkit.sh simulator --probes` before `test-corkkit.sh`; `bash scripts/build-app.sh`) (verified 2026-12-31: Current state, CI child jobs (`Apple`, XcodeGen as its only download), and Validate updated; `npm run lint:markdown` 0 issues)
- [x] T021 [P] Update `CONTRIBUTING.md` (Checks: the same commands as T020, and what `build-app.sh` needs) and `README.md` (status: the app builds as a placeholder; nothing to install yet) (verified 2026-12-31: CONTRIBUTING intro and Checks, README status updated; lint 0 issues)
- [x] T022 [P] Update `docs/architecture.md`: Targets table with target names and bundle identifiers per [data-model.md](data-model.md) (`Targets.Bundle identifier`), App Group membership per `Entitlements.com.apple.security.application-groups` (not the report extension), `apple/project.yml`, and a link to ADR 0008 (verified 2026-12-31: Targets table with folders, a bundle identifier and App Group table, ADR 0008 link)
- [x] T023 [P] Update `PROJECT-BRIEF.md`: open question 1 resolved (bundle identifiers decided 2026-12-31, ADR 0008), the stage line (the Xcode project exists), and the date (verified 2026-12-31: stage line, a "Bundle identifiers (2026-12-31)" decision, open question removed and the rest renumbered (only spec 002 referred to them by number); date already 2026-12-31)
- [x] T024 Check `docs/adr/0008-bundle-identifiers.md` against what was built; keep it Proposed unless the maintainer accepts it, and update `docs/roadmap.md`'s #3 line only once the maintainer accepts it (verified 2026-12-31: all five identifiers and the App Group match `project.yml`, the entitlements, and the built `Info.plist`s; the maintainer accepted ADR 0008 on 2026-12-31; `docs/roadmap.md` marks #3 done)
- [x] T025 Review against the contracts: the four stubs in `apple/CorkMonitor/`, `apple/CorkShieldConfiguration/`, `apple/CorkShieldAction/`, and `apple/CorkReport/` match [contracts/project.md](contracts/project.md) (Behaviour of the stubs) with no App Group, ManagedSettings, or logging calls (FR-007); `git grep -n -E "DEVELOPMENT_TEAM|PROVISIONING_PROFILE|CODE_SIGN_IDENTITY" apple/` finds nothing (FR-013); `docs/adr/0008-bundle-identifiers.md` matches the built identifiers (FR-011); `npm run lint:markdown` passes and T020–T023's documents say what FR-012 lists (FR-012) (verified 2026-12-31: no App Group, store, logging, or network calls in `apple/cork/` or the stubs; the shield action only calls `completionHandler(.close)` (3×); `git grep` for signing settings finds nothing; lint 0 issues)

---

## Phase 7: Verification and documentation

- [x] TV01 Fill the plan's Verification table with each command, result, and evidence (done 2026-12-31: every FR and SC filled; FR-010 and SC-005 await the hosted run, SC-007 awaits ADR 0008)
- [x] TV02 Update directly related documentation and the changelog's Unreleased section (no entry expected: nothing is installable or user-facing; confirm) (confirmed 2026-12-31: no CHANGELOG entry, since there is still nothing to install or use; docs per T020–T023)
- [x] TV03 Update the release contract or issue checklists only as far as the evidence supports (confirmed 2026-12-31: `docs/release-alpha.md` unchanged (N-10 already cites #3); issues and milestones untouched, as agents change them only when asked)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: none
- **Foundational (Phase 2)**: none; T004 needs T002 and T003. Blocks all stories.
- **US1 (Phase 3)**: needs T001 and T002
- **US3 (Phase 4)**: needs US1's `build-app.sh` (T012) for T016; T015 can start after Phase 2
- **US2 (Phase 5)**: needs US1 (`build-app.sh` must exist); comes after US3 so CI runs the scan from its first run
- **Polish (Phase 6)** and **Verification (Phase 7)**: after the stories

### User Story Dependencies

- **US1 (P1)**: independent after Phase 2
- **US2 (P2)**: depends on US1's script; independently checkable
- **US3 (P3)**: depends on US1's script for wiring; the scan script itself is independent

### Within Each User Story

- US1: source, plist, and entitlements files (T005–T010) before `project.yml`
  (T011), before `build-app.sh` (T012, T013), before verification (T014)
- US3: the scan script (T015) before wiring (T016) before verification (T017)
- US2: the CI change (T018) before verification (T019)

### Parallel Opportunities

- T003 runs beside T002
- T005–T010 are six independent files or folders
- T015 can be written while US1 is in progress
- T020–T023 touch different documents

---

## Parallel Example: User Story 1

```bash
Task: "Create apple/cork/CorkApp.swift (T005)"
Task: "Create the CorkMonitor stub and Info.plist (T006)"
Task: "Create the CorkShieldConfiguration stub and Info.plist (T007)"
Task: "Create the CorkShieldAction stub and Info.plist (T008)"
Task: "Create the CorkReport stub and Info.plist (T009)"
Task: "Create the five entitlements files (T010)"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1 and Phase 2
2. Phase 3 (US1)
3. **Stop and validate**: `build-app.sh` and the simulator launch

### Incremental Delivery

1. Setup and Foundational: the release-safe core build is the default
2. US1: the app builds and launches locally
3. US3: every build proves release-safe linking
4. US2: CI runs all of it on every pull request
5. Polish and verification, then the pull request

US3 comes before US2 so the CI job's first run already includes the symbol scan.

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps a task to its user story for traceability
- Keep each stub as small as [contracts/project.md](contracts/project.md) describes;
  no logic beyond `.close`
- Use the dedicated `cork iPhone 17 Pro` simulator; other kafkade projects share
  the default one
- Avoid: committing `apple/cork.xcodeproj`, `target/`, or any team identifier

## Completion rules

- Tick a task only after its check passes, and note the evidence on the task
  line, for example `- [x] T012 … (verified: bash scripts/build-app.sh passed)`.
- If the implementation contradicts the plan, stop and propose a revision for
  the plan's "Revisions" section instead of changing the design silently.
- Follow the repository's Git policy. Never commit: when a phase of tasks is
  done, stage it and propose a commit as `/speckit-git-commit` describes.
