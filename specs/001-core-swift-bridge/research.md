# Research: Rust core and Swift bridge

Phase 0 for [plan.md](plan.md). Sources are this repository, the local toolchain
(2026-12-14), and `kafkade/rook`'s working UniFFI bridge, used as a reference only:
cork copies no code from it and doesn't depend on it.

## R1: How UniFFI reports a Rust panic to Swift

- **Finding**: UniFFI's scaffolding catches every panic (`catch_unwind`) and returns
  an "unexpected error" status, so no panic unwinds into Swift. The generated Swift
  then differs by signature. An export that returns `Result<_, E>` becomes a
  `throws` function, and a panic surfaces as `UniffiInternalError.rustPanic`. An
  export that can't fail is called with `try!`, so a panic crashes the process.
  Evidence: rook's generated `RookKit.swift` (UniFFI 0.33.0), where `rustCall` and
  `rustCallWithError` throw `rustPanic` on `CALL_UNEXPECTED_ERROR` and infallible
  functions use `try! rustCall`.
- **Decision**: Every function `cork-ffi` exports returns `Result<_, CoreError>`,
  even when it can't fail today. `CorkKit` maps `rustPanic` to
  `CorkError.coreUnavailable` and refuses further calls (D2). The release profile
  keeps `panic = "unwind"`, the default; `panic = "abort"` would bypass
  `catch_unwind`.
- **Rationale**: This is the only shape that makes D2 true for every call.
- **Alternatives considered**: infallible exports with `try!` (crash on panic,
  rejected by D2); `panic = "abort"` (D2 option B, rejected).
- **Residual risk**: generated object lifecycle calls (`clone`, `free`) still use
  `try!`. cork exports no objects in this feature; #10 must re-check this when it
  adds any.

## R2: Toolchain and UniFFI versions

- **Decision**: Rust 1.100.1 through `rust-toolchain.toml` (minimal profile, with
  `rustfmt`, `clippy`, and the `aarch64-apple-ios` and `aarch64-apple-ios-sim`
  targets), edition 2024, and `uniffi = "0.33.0"` with proc-macro scaffolding
  (`uniffi::setup_scaffolding!`) and an in-repo `uniffi-bindgen` binary behind a
  `bindgen` feature. `Cargo.lock` is committed.
- **Rationale**: These are the versions rook builds and tests with today. rustup is
  preinstalled on GitHub-hosted Linux and macOS runners and reads
  `rust-toolchain.toml`, so CI adds no action and no unpinned download.
- **Alternatives considered**: UDL files (more files, same result); a globally
  installed `uniffi-bindgen` (unpinned, drifts from the library).

## R3: Packaging the library for an iOS-only Swift package

- **Decision**: `scripts/build-corkkit.sh` builds `cork-ffi` as a static library for
  the iOS simulator (and, with `all`, the device), generates the Swift bindings from
  a host build, and wraps the libraries and headers in `CorkFFI.xcframework`.
  `apple/CorkKit/Package.swift` declares `.iOS("26.5")` only and uses the
  XCFramework as a local `binaryTarget`. All of it is generated and ignored (D3).
- **Rationale**: A binary target links without unsafe linker flags or an Xcode
  project, so `CorkKit` builds and tests on its own before #3 (D4). The host build
  only runs the bindings generator; `CorkKit` declares no macOS platform (N-10).
- **Alternatives considered**: `systemLibrary` with a library search path set by an
  Xcode project (rook's approach; needs #3's project); `swift test` on macOS (needs
  a macOS platform, rejected by D4).

## R4: Running the CorkKit tests on a simulator

- **Decision**: `xcodebuild test` on the package scheme `CorkKit` with destination
  `platform=iOS Simulator,name=iPhone 17 Pro,OS=26.5`. CI selects Xcode 26.6 on the
  `macos-26` runner with `DEVELOPER_DIR`; locally any Xcode with the iOS 26.5
  runtime works (this machine: Xcode 27.2, runtimes 26.5 and 27.0 installed).
- **Rationale**: iOS 26.5 is the architecture's minimum target. Rook's CI already
  uses that runner, Xcode path, and runtime.
- **Alternatives considered**: the newest runtime only (wouldn't test the minimum).
- **Open**: whether the runner image keeps that Xcode path; the first CI run proves
  it (verification FR-006).

## R5: Proving calls run off the main actor and in order

- **Decision**: `CorkCore` is a plain Swift `actor` (not `@MainActor`) whose methods
  call the synchronous Rust API without suspending. A debug
  `dispatchPrecondition(condition: .notOnQueue(.main))` guards each call, and tests
  call from a `@MainActor` context and run many calls concurrently.
- **Rationale**: A non-main actor never runs on the main thread. With no `await`
  inside a core call, the actor can't interleave two calls.

## R6: Testing the error and panic paths without shipping them

- **Decision**: A `probes` Cargo feature on `cork-ffi` adds `probe_error` and
  `probe_panic`. `scripts/build-corkkit.sh` enables it, because that build exists
  for `CorkKit` tests; #3 builds the app without it. `CorkKit` itself has no probe
  wrappers: its tests use `@testable import CorkKit` and pass the generated probe
  functions to the actor's internal call path, so a build without probes still
  compiles `CorkKit`.
- **Rationale**: SC-002 needs real round trips through generated code and the real
  actor, and release builds shouldn't export a way to panic.
- **Alternatives considered**: always exporting the probes (dead code in the app);
  testing only on the Rust side (doesn't prove the Swift behaviour).

## R7: CI shape (D5)

- **Decision**: Add a `rust` job on `ubuntu-24.04` (`scripts/check-rust.sh`: fmt,
  clippy with warnings denied, tests) and a `corkkit` job on `macos-26`
  (`scripts/build-corkkit.sh simulator`, then `scripts/test-corkkit.sh`). Both join
  `CI Pass`'s `needs`, and `CI Pass` requires every result to be `success`. The
  `Markdown` job is unchanged.
- **Rationale**: The required check stays `CI Pass`, so github-infra needs no
  change. The only action is `actions/checkout`.
- **Cost**: the macOS job runs on every pull request, including documentation-only
  ones, until path routing is added (spec, Out of scope).
