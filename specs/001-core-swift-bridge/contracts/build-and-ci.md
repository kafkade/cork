# Contract: build commands and CI jobs

## Local commands

| Command | Does | Needs |
| --- | --- | --- |
| `bash scripts/check-rust.sh` | `cargo fmt --all --check`; `cargo clippy --locked --workspace --all-targets --all-features -- -D warnings`; `cargo test --locked --workspace --all-features` | rustup (reads `rust-toolchain.toml`); Linux or macOS |
| `bash scripts/build-corkkit.sh [simulator\|all]` | Builds `cork-ffi` (with `probes`), generates the Swift bindings, and assembles `CorkFFI.xcframework`; `simulator` is the default, `all` adds the device slice | Apple Silicon macOS, Xcode with the iOS 26.5 SDK |
| `bash scripts/test-corkkit.sh` | `xcodebuild test` for the `CorkKit` scheme on an iOS 26.5 simulator (`CORK_SIMULATOR` overrides the device name, default `iPhone 17 Pro`) | The build above; the iOS 26.5 simulator runtime |

`build-corkkit.sh` stops with a clear message, building nothing, on anything other
than Apple Silicon macOS. Generated outputs are ignored by Git (D3):
`apple/CorkKit/Sources/CorkKit/Generated/`, `apple/CorkKit/CorkFFI.xcframework/`,
`apple/CorkKit/.build/`, `apple/CorkKit/.swiftpm/`, and `target/`.

## CI jobs (`.github/workflows/ci.yml`)

| Job id | Name | Runner | Steps |
| --- | --- | --- | --- |
| `markdown` | Markdown | `ubuntu-24.04` | Unchanged |
| `rust` | Rust | `ubuntu-24.04` | checkout; `rustup show`; `bash scripts/check-rust.sh` |
| `corkkit` | CorkKit | `macos-26`, `DEVELOPER_DIR=/Applications/Xcode_26.6.app/Contents/Developer` | checkout; `xcodebuild -version`, `rustup show`, `xcrun simctl list runtimes`; `bash scripts/build-corkkit.sh simulator`; `bash scripts/test-corkkit.sh` |
| `ci-pass` | **CI Pass** (name unchanged) | `ubuntu-24.04` | `needs: [markdown, rust, corkkit]`; fails unless every result is `success` |

- Only `actions/checkout` is used, SHA-pinned as today.
- Rust comes from the runner's preinstalled rustup, pinned by `rust-toolchain.toml`;
  crates are pinned by `Cargo.lock` (`--locked`). Xcode is the runner's
  preinstalled version, selected by path. Nothing else is downloaded.
- Required checks are unchanged (`CI Pass` only), so `github-infra` needs no change.
