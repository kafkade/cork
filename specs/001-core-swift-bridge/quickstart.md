# Quickstart: validate the Rust core and Swift bridge

Runnable checks that prove the feature works end to end. Commands and jobs are
defined in [contracts/build-and-ci.md](contracts/build-and-ci.md); the API in
[contracts/corkkit.md](contracts/corkkit.md).

## Prerequisites

- rustup (it installs Rust 1.100.1 and the iOS targets from `rust-toolchain.toml` on
  first use).
- For the Swift steps: Apple Silicon macOS and Xcode with the iOS 26.5 simulator
  runtime (`xcrun simctl list runtimes` lists `iOS 26.5`).

## 1. Rust checks (any platform)

```sh
bash scripts/check-rust.sh
```

Expected: formatting and clippy are clean, and every test passes, including
`cork-core`'s version test and `cork-ffi`'s tests that every export returns
`Result`.

## 2. Build `CorkKit` (macOS)

```sh
bash scripts/build-corkkit.sh simulator
git status --short
```

Expected: the bindings and `CorkFFI.xcframework` are generated, and `git status`
shows none of them (D3).

## 3. Swift round trip on a simulator (macOS)

```sh
bash scripts/test-corkkit.sh
```

Expected: these `CorkKitTests` pass on iOS 26.5:

| Test | Proves |
| --- | --- |
| version round trip | `CorkCore().version()` equals the crate version (US1, SC-002) |
| off the main actor | calls made from the main actor run off it (SC-005) |
| serialized calls | many concurrent calls complete in order without overlap (US1) |
| typed error | `probeError` throws `CorkError.core(.InvalidInput)` (US3) |
| panic disables the core | `probePanic` throws `coreUnavailable`, and a following `version()` throws it too without calling the core (US3, D2) |

Run the panic test in its own test process or last, since it disables the core for
the process by design.

## 4. CI

Open a pull request. Expected: `Markdown`, `Rust`, and `CorkKit` run and `CI Pass`
passes. To prove the gate (SC-003), the maintainer pushes a throwaway commit with a
deliberately failing Rust test and sees `Rust` and `CI Pass` fail; agents can't push,
so until then the gate is shown by `CI Pass`'s `needs` and its result check.

## 5. Unsupported host

On Linux or an Intel Mac, `bash scripts/build-corkkit.sh` exits non-zero with a
message naming the requirement and creates nothing.
