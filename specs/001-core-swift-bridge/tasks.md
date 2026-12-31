# Tasks: Rust core and Swift bridge

**Input**: Design documents from `specs/001-core-swift-bridge/`

**Prerequisites**: [plan.md](plan.md) (Accepted 2026-12-14), [spec.md](spec.md)
(Accepted 2026-12-14), [research.md](research.md), [data-model.md](data-model.md),
[contracts/](contracts/), [quickstart.md](quickstart.md),
[ADR 0007](../../docs/adr/0007-core-errors-and-panics.md) (Accepted)

**Tests**: Required. SC-002 and SC-005 name Swift tests, and FR-004 needs a panic
test.

**Organization**: Tasks are grouped by user story so each story can be built and
checked on its own.

**Authorization**: Implementation needs the maintainer's separate go-ahead. Leave
every change uncommitted (AGENTS.md, Git policy).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: The user story the task belongs to (US1, US2, US3)

## Phase 1: Setup (shared infrastructure)

**Purpose**: Toolchain, workspace, and ignore rules.

- [x] T001 Create the workspace manifest in `Cargo.toml`: members `crates/cork-core` and `crates/cork-ffi`; `[workspace.package]` with version `0.1.0`, edition `2024`, license `MIT` (now `AGPL-3.0-only`, #34), `publish = false`; `[workspace.dependencies]` `uniffi = "0.33.0"` and `thiserror = "2"`; `[profile.release]` `opt-level = "s"`, `lto = "thin"`, and no `panic` key, so it stays `unwind` (research R1, ADR 0007) (verified: bash scripts/check-rust.sh passed 2026-12-14)
- [x] T002 [P] Create `rust-toolchain.toml`: channel `1.100.1`, profile `minimal`, components `rustfmt` and `clippy`, targets `aarch64-apple-ios` and `aarch64-apple-ios-sim` (research R2) (verified: rustc 1.100.1 selected; bash scripts/check-rust.sh passed 2026-12-14)
- [x] T003 [P] Add the generated paths from `contracts/build-and-ci.md` to `.gitignore`: `/apple/CorkKit/Sources/CorkKit/Generated/`, `/apple/CorkKit/CorkFFI.xcframework/`, `/apple/CorkKit/.build/`, `/apple/CorkKit/.swiftpm/` (`/target/` is already there) (D3) (verified: entries added to .gitignore)

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: Both crates build, and the Rust checks run. Every story depends on this.

- [x] T004 Create `crates/cork-core/Cargo.toml` inheriting the workspace package fields, depending only on `thiserror`; it must not depend on `uniffi` (FR-001, D1) (verified: cargo tree -p cork-core shows no uniffi)
- [x] T005 Implement `crates/cork-core/src/lib.rs`: `pub fn version() -> &'static str` returning `env!("CARGO_PKG_VERSION")`, and `pub enum CoreError { InvalidInput { reason: &'static str } }` with `thiserror` per `data-model.md` `CoreError.reason` (fixed, developer-facing, never user data); unit test that `version()` equals the package version; no I/O (verified: bash scripts/check-rust.sh passed 2026-12-14, version test ok)
- [x] T006 Create `crates/cork-ffi/Cargo.toml`: `crate-type = ["staticlib", "cdylib", "rlib"]`; features `bindgen = ["uniffi/cli"]` and `probes = []`; `[[bin]] uniffi-bindgen` at `src/bin/uniffi-bindgen.rs` with `required-features = ["bindgen"]`; dependencies `cork-core` (path), `uniffi`, `thiserror` (verified: bash scripts/check-rust.sh passed 2026-12-14)
- [x] T007 [P] Create `crates/cork-ffi/uniffi.toml`: `[bindings.swift]` `module_name = "CorkKit"`, `ffi_module_name = "CorkFFI"`, `generate_module_map = true` (`contracts/core-ffi.md`) (verified: file created; used by bindgen in T012)
- [x] T008 [P] Create `crates/cork-ffi/src/bin/uniffi-bindgen.rs` calling `uniffi::uniffi_bindgen_main()` (verified: binary builds under --all-features)
- [x] T009 Implement `crates/cork-ffi/src/lib.rs`: `uniffi::setup_scaffolding!()`; an exported `CoreError` (`#[derive(uniffi::Error)]`, variant `InvalidInput { reason: String }`) with `From<cork_core::CoreError>`, keeping `data-model.md` `CoreError.reason` free of user data; `#[uniffi::export] fn core_version() -> Result<String, CoreError>` (`contracts/core-ffi.md`, ADR 0007) (verified: bash scripts/check-rust.sh passed 2026-12-14, 2 cork-ffi tests ok)
- [x] T010 Generate and keep `Cargo.lock` with `cargo generate-lockfile`, then confirm `cargo tree -p cork-core` lists no `uniffi` (FR-001) (verified: uniffi 0.33.0 locked; cargo tree -p cork-core has 0 uniffi lines)
- [x] T011 Create `scripts/check-rust.sh` (`set -euo pipefail`, cd to the repository root): `cargo fmt --all --check`, `cargo clippy --locked --workspace --all-targets --all-features -- -D warnings`, `cargo test --locked --workspace --all-features` (`contracts/build-and-ci.md`) (verified: bash scripts/check-rust.sh passed 2026-12-14 (exit 0))

**Checkpoint**: `bash scripts/check-rust.sh` passes on macOS (quickstart step 1).

---

## Phase 3: User Story 1 - Call the core from Swift (Priority: P1) MVP

**Goal**: A Swift test calls the core through `CorkKit` on an iOS simulator and gets
the core's answer.

**Independent test**: `bash scripts/build-corkkit.sh simulator` then
`bash scripts/test-corkkit.sh` pass on a clean clone (quickstart steps 2 and 3,
first three tests).

- [x] T012 [US1] Create `scripts/build-corkkit.sh [simulator|all]` per `contracts/build-and-ci.md` and research R3: exit 2 with a message unless the host is Darwin arm64, building nothing; set `IPHONEOS_DEPLOYMENT_TARGET=26.5`; `cargo build --locked --release -p cork-ffi --features probes` for the host and run `cargo run --locked -p cork-ffi --features bindgen,probes --bin uniffi-bindgen -- generate --library target/release/libcork_ffi.dylib --language swift --out-dir apple/CorkKit/Sources/CorkKit/Generated`; build `aarch64-apple-ios-sim` (plus `aarch64-apple-ios` for `all`) with `--features probes`; stage `CorkFFI.h` and the module map as `module.modulemap` in a headers folder under `target/`; replace `apple/CorkKit/CorkFFI.xcframework` with `xcodebuild -create-xcframework` (verified: bash scripts/build-corkkit.sh simulator generated bindings and ios-arm64-simulator CorkFFI.xcframework)
- [x] T013 [US1] Create `apple/CorkKit/Package.swift` (tools 6.0): `platforms: [.iOS("26.5")]` only (FR-008); library product `CorkKit`; `.binaryTarget(name: "CorkFFI", path: "CorkFFI.xcframework")`; target `CorkKit` depending on `CorkFFI` and excluding `Generated/CorkFFI.h` and `Generated/CorkFFI.modulemap`; test target `CorkKitTests` (verified: CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 3 tests passed on iOS 26.5, Xcode 27.2)
- [x] T014 [US1] Implement `apple/CorkKit/Sources/CorkKit/CorkCore.swift` per `contracts/corkkit.md`: `public enum CorkError` with `core(CoreError)` and `coreUnavailable` (`data-model.md` `CorkError`); `public actor CorkCore` with `public init()`, an internal `func call<T>(_ body: () throws -> T) throws -> T` that runs `body` synchronously with a debug `dispatchPrecondition(condition: .notOnQueue(.main))` (research R5), and `public func version() throws -> String` routed through `call`; nothing logged (verified: CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 3 tests passed on iOS 26.5, Xcode 27.2; panic path is mapped from any non-CoreError error, see plan Revisions)
- [x] T015 [P] [US1] Create `scripts/test-corkkit.sh`: from `apple/CorkKit`, `xcodebuild test -scheme CorkKit -destination "platform=iOS Simulator,name=${CORK_SIMULATOR:-iPhone 17 Pro},OS=26.5"` (research R4) (verified: CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 3 tests passed on iOS 26.5, Xcode 27.2)
- [x] T016 [P] [US1] Write `apple/CorkKit/Tests/CorkKitTests/CorkCoreTests.swift`: version round trip (`version()` returns a string matching `^\d+\.\d+\.\d+$`; the exact value is checked by `cork-core`'s Rust test); off the main actor (call from a `@MainActor` test, actor body records it isn't on the main thread); serialized calls (a task group of many concurrent `version()` calls all succeed without overlap) (verified: CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 3 tests passed on iOS 26.5, Xcode 27.2)
- [x] T017 [US1] Run quickstart steps 2 and 3 locally, confirm `git status --short` lists no generated files (FR-005), and record the results for TV01 (verified: git status lists no generated files; Generated/, CorkFFI.xcframework/, target/ ignored)

**Checkpoint**: US1 is independently demonstrable: the core answers Swift on an iOS
simulator.

---

## Phase 4: User Story 2 - CI guards the core and the bridge (Priority: P2)

**Goal**: A pull request that breaks the Rust checks or `CorkKit` fails `CI Pass`.

**Independent test**: `.github/workflows/ci.yml` has `rust` and `corkkit` jobs in
`ci-pass`'s `needs`, only `actions/checkout` is used, and the PR's CI run passes.

- [x] T018 [US2] Add job `rust` (name `Rust`, `ubuntu-24.04`, timeout 20) to `.github/workflows/ci.yml`: checkout at the existing pinned SHA with `persist-credentials: false`, `rustup show`, `bash scripts/check-rust.sh` (D5, `contracts/build-and-ci.md`) (verified: actionlint ok; yaml jobs markdown, rust, corkkit, ci-pass)
- [x] T019 [US2] Add job `corkkit` (name `CorkKit`, `macos-26`, timeout 45, `DEVELOPER_DIR: /Applications/Xcode_26.6.app/Contents/Developer`) to `.github/workflows/ci.yml`: checkout as above; print `xcodebuild -version`, `rustup show`, `xcrun simctl list runtimes`; `bash scripts/build-corkkit.sh simulator`; `bash scripts/test-corkkit.sh` (verified: actionlint ok; first run on macos-26 pending the maintainer's push)
- [x] T020 [US2] Update `ci-pass` in `.github/workflows/ci.yml`: keep `name: CI Pass`; `needs: [markdown, rust, corkkit]`; fail unless `RESULTS` is non-empty and every result is `success` (drop the Markdown-only check or extend it to each job) (verified: CI Pass step simulated locally: all success exits 0; failure, skipped, cancelled, or empty exit 1)
- [x] T021 [US2] Check the workflow: it parses as YAML, `grep -n "uses:" .github/workflows/ci.yml` shows only `actions/checkout` at its pinned SHA, and no step downloads a tool (FR-007, SC-004) (verified: only actions/checkout at its pinned SHA; no new downloads (curl is the existing checksummed Node step))

**Checkpoint**: The workflow is ready; its first run happens when the maintainer
pushes.

---

## Phase 5: User Story 3 - Failures cross the boundary safely (Priority: P3)

**Goal**: Core errors arrive as typed Swift errors; a panic arrives as
`coreUnavailable` and disables the core for the process (D2, ADR 0007).

**Independent test**: the typed-error and panic tests pass (quickstart step 3, last
two tests).

- [x] T022 [US3] Add `#[cfg(feature = "probes")]` exports to `crates/cork-ffi/src/lib.rs`: `probe_error() -> Result<(), CoreError>` returning `InvalidInput { reason: "probe" }`, and `probe_panic() -> Result<(), CoreError>` that panics (`contracts/core-ffi.md`, research R6) (verified: build-corkkit.sh generated probeError and probePanic in the bindings)
- [x] T023 [US3] Add Rust tests in `crates/cork-ffi/src/lib.rs`, behind `probes`: `probe_error` returns that error; `probe_panic` panics (`#[should_panic]`) (verified: bash scripts/check-rust.sh: probe_error_returns_invalid_input and probe_panic_panics ok)
- [x] T024 [US3] Extend `call` in `apple/CorkKit/Sources/CorkKit/CorkCore.swift`: a process-wide latch (`Mutex<Bool>` from `Synchronization`) implementing `data-model.md` `CorkCore` state (`ready` → `unavailable`, no way back); when latched, throw `CorkError.coreUnavailable` without calling the core; map `CoreError` to `.core(_)`; map `UniffiInternalError.rustPanic` to `.coreUnavailable`, set the latch, and drop the message (`data-model.md` `CorkError.coreUnavailable`) (verified: implemented in call() with T014; CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 4 + 1 tests passed; removing the latch makes testPanicMakesTheCoreUnavailable fail)
- [x] T025 [P] [US3] Add the typed-error test to `apple/CorkKit/Tests/CorkKitTests/CorkCoreTests.swift`: `call { try probeError() }` throws `CorkError.core(.InvalidInput(reason: "probe"))` (verified: CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 4 + 1 tests passed (testCoreErrorsArriveTyped))
- [x] T026 [P] [US3] Write `apple/CorkKit/Tests/CorkKitTests/CorkCorePanicTests.swift`: `call { try probePanic() }` throws `.coreUnavailable`, then `version()` on a new `CorkCore` throws `.coreUnavailable` too (verified: CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 4 + 1 tests passed (testPanicMakesTheCoreUnavailable))
- [x] T027 [US3] Make the panic tests run last, in their own pass, in `scripts/test-corkkit.sh`: first `-skip-testing:CorkKitTests/CorkCorePanicTests`, then `test-without-building -only-testing:CorkKitTests/CorkCorePanicTests` (quickstart step 3) (verified: CORK_SIMULATOR='cork iPhone 17 Pro' bash scripts/test-corkkit.sh: 4 + 1 tests passed; panic pass runs after the main pass via test-without-building)

**Checkpoint**: All three stories work; `check-rust.sh` and `test-corkkit.sh` pass.

---

## Phase 6: Polish and cross-cutting concerns

- [x] T028 [P] Update `AGENTS.md`: "Validate" lists `bash scripts/check-rust.sh`, `bash scripts/build-corkkit.sh`, and `bash scripts/test-corkkit.sh` next to the Markdown commands; the CI paragraph names the `Rust` and `CorkKit` jobs and drops "every change runs Markdown lint" as the only job; "Current state" no longer says there are no Rust crates (FR-009) (verified: npm run lint:markdown 0 issues)
- [x] T029 [P] Update the "Checks" section of `CONTRIBUTING.md` with the three commands and their host requirements (FR-009) (verified: npm run lint:markdown 0 issues)
- [x] T030 [P] Update `docs/architecture.md`: paths `crates/cork-core`, `crates/cork-ffi`, `apple/CorkKit`; the generated `CorkFFI.xcframework`; the panic rule with a link to ADR 0007 (FR-009) (verified: npm run lint:markdown 0 issues)
- [x] T031 Run `bash scripts/check-rust.sh`, `bash scripts/build-corkkit.sh simulator`, `bash scripts/test-corkkit.sh`, and `npm run lint:markdown`; on a non-arm64 host or Linux check, confirm `build-corkkit.sh` exits non-zero and creates nothing (quickstart step 5) (verified: fresh copy without generated files: check-rust.sh, build-corkkit.sh simulator, test-corkkit.sh all passed; faked Linux uname made build-corkkit.sh exit 2 creating nothing; npm run lint:markdown 0 issues)

---

## Dependencies and execution order

### Phase dependencies

- **Setup (Phase 1)**: none.
- **Foundational (Phase 2)**: after Setup; blocks every story.
- **US1 (Phase 3)**: after Foundational. The MVP.
- **US2 (Phase 4)**: after Foundational for the `Rust` job; the `CorkKit` job runs
  the US1 scripts, so finish US1 before relying on it.
- **US3 (Phase 5)**: after US1 (it extends `CorkCore.swift` and `test-corkkit.sh`).
- **Polish (Phase 6)**: after the stories it documents.

### Story order

US1 → US3, with US2 in parallel once US1's scripts exist.

### Parallel opportunities

- Setup: T002 and T003 alongside T001.
- Foundational: T007 and T008 alongside T006.
- US1: T015 and T016 once T013 and T014 are done.
- US3: T025 and T026 once T024 is done.
- Polish: T028, T029, and T030 together.

## Parallel example: User Story 1

```text
After T014:
Task: "Create scripts/test-corkkit.sh"                              (T015)
Task: "Write apple/CorkKit/Tests/CorkKitTests/CorkCoreTests.swift"  (T016)
```

## Implementation strategy

### MVP first (User Story 1 only)

1. Phase 1 and Phase 2: the crates build and `check-rust.sh` passes.
2. Phase 3: the Swift round trip on a simulator.
3. Stop and validate with quickstart steps 1 to 3.

### Incremental delivery

1. MVP (US1).
2. Add US2: CI guards it from the first push.
3. Add US3: errors and panics, per ADR 0007.
4. Polish: docs and the verification table.

This fits one PR. If the maintainer prefers two, split after US2 (bridge and CI),
then US3.

## Notes

- `[P]` tasks touch different files and don't depend on unfinished work.
- `CHANGELOG.md`: nothing here is user-facing, so no Unreleased entry is expected
  (AGENTS.md, Pull requests and changelog).

## Completion rules

- Tick a task only after its check passes, and note the evidence on the task
  line, for example `- [x] T012 … (verified: cargo test -p core passed)`.
- If the implementation contradicts the plan, stop and propose a revision for
  the plan's "Revisions" section instead of changing the design silently.
- Follow the repository's Git policy; don't commit unless `AGENTS.md` allows
  it.

## Phase N+1: Verification and documentation

- [x] TV01 Fill the plan's Verification table with each command, result, and evidence (verified: plan Verification table filled; FR-006 passed in PR #29 CI; SC-003 push check pending)
- [x] TV02 Update directly related documentation and the changelog's Unreleased section (verified: AGENTS.md, CONTRIBUTING.md, docs/architecture.md updated; no CHANGELOG entry because nothing is user-facing (AGENTS.md))
- [x] TV03 Update the release contract or issue checklists only as far as the evidence supports (verified: no change: docs/release-alpha.md is still a draft and agents don't edit issues; #2's Done-when is met locally, CI pending)
