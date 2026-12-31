# Contract: build commands and CI jobs

Changes to [spec 001's contract](../../001-core-swift-bridge/contracts/build-and-ci.md)
are marked **new** or **changed**.

## Local commands

| Command | Does | Needs |
| --- | --- | --- |
| `bash scripts/check-rust.sh` | Unchanged | rustup |
| `bash scripts/build-corkkit.sh [simulator\|all] [--probes]` | **Changed**: builds `cork-ffi` **without** `probes` unless `--probes` is given; otherwise unchanged (bindings, `CorkFFI.xcframework`; `all` adds the device slice) | Apple Silicon macOS, Xcode with the iOS 26.5 SDK |
| `bash scripts/test-corkkit.sh` | **Changed**: first checks that the generated bindings include the probes, and stops with "run `bash scripts/build-corkkit.sh simulator --probes` first" if not; then runs the tests as before | A `--probes` build; the iOS 26.5 simulator runtime |
| `bash scripts/install-xcodegen.sh` | **New**: downloads XcodeGen 2.49.1, verifies its SHA-256, unpacks it to `target/tools/xcodegen-2.49.1/`, and prints the binary's path; does nothing if it's already there and verified | macOS, `curl`, `shasum`, `unzip` |
| `bash scripts/build-app.sh [simulator\|all]` | **New**: see below | Apple Silicon macOS, Xcode with the iOS 26.5 SDK |
| `bash scripts/check-app-bundle.sh <path/to/cork.app>` | **New**: the symbol scan in step 6 below, on one built app; `build-app.sh` calls it | Xcode command-line tools (`nm`, `file`) |

### `build-app.sh`

1. Stops with a clear message, building nothing, unless on Apple Silicon macOS.
2. Runs `install-xcodegen.sh`, then `build-corkkit.sh <mode>` **without**
   `--probes` (`simulator` → simulator slice; `all` → simulator and device).
3. Runs `xcodegen generate --spec apple/project.yml`.
4. Checks the generated build settings and entitlements files
   ([R6](../research.md#r6-checking-identifiers-destinations-and-entitlements)).
5. Builds scheme `cork`, configuration Release, `CODE_SIGNING_ALLOWED=NO`, derived
   data in `target/app/`, for `generic/platform=iOS Simulator`, and for `all` also
   `generic/platform=iOS`.
6. Runs `check-app-bundle.sh` on each built `cork.app`, which scans every Mach-O
   file in it
   ([R3](../research.md#r3-proving-no-probes-and-no-core-in-the-extensions)) and
   fails on:
   - any `uniffi_cork_ffi_(fn|checksum)_func_probe_` symbol;
   - any `uniffi_cork_ffi` or `7CorkKit` symbol in an extension;
   - no `uniffi_cork_ffi_fn_func_core_version` in the app.
7. Prints the path of each built `cork.app`.

Exit code 0 only if every step passes. Everything it writes is ignored by Git:
`target/`, `apple/cork.xcodeproj/`, and `CorkKit`'s generated files.

## CI jobs (`.github/workflows/ci.yml`)

| Job id | Name | Runner | Steps |
| --- | --- | --- | --- |
| `markdown` | Markdown | `ubuntu-24.04` | Unchanged |
| `rust` | Rust | `ubuntu-24.04` | Unchanged |
| `apple` (**changed** from `corkkit`) | Apple | `macos-26`, `DEVELOPER_DIR=/Applications/Xcode_26.6.app/Contents/Developer`, timeout 60 minutes | checkout; show toolchains; `bash scripts/build-corkkit.sh simulator --probes`; `bash scripts/test-corkkit.sh`; `bash scripts/build-app.sh all` |
| `ci-pass` | **CI Pass** (name unchanged) | `ubuntu-24.04` | `needs: [markdown, rust, apple]`; fails unless every result is `success` |

- Only `actions/checkout` is used, SHA-pinned as today.
- XcodeGen is the only new download, pinned by version and SHA-256 in
  `install-xcodegen.sh`.
- Required checks are unchanged (`CI Pass` only), so `github-infra` needs no
  change. The child job's display name changes from `CorkKit` to `Apple`;
  `AGENTS.md` lists child jobs by name and is updated.
