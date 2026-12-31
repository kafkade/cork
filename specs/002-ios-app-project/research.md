# Research: iPhone app project with four Screen Time extensions

Phase 0 for [plan.md](plan.md). Sources: this repository, XcodeGen's 2.49.1 release
and project-spec documentation, and a throwaway spike built on 2026-12-31 in
`/tmp` (Xcode 27.3, iOS 26.5 deployment target, macOS arm64, the dedicated
`cork iPhone 17 Pro` simulator on iOS 26.5). The spike isn't in the repository;
its findings are below. No code was copied from other projects.

## R1: XcodeGen version and how it's installed

- **Finding**: XcodeGen 2.49.1 (released 2026-12-10) is the latest. Its release
  asset `xcodegen.zip` has SHA-256
  `85a9fc411a8d0c1679093b9cd56f6cc4d6b360758eb8a0819cc730e10730f63b`, matching
  the digest GitHub publishes for the asset and the downloaded file. It unpacks to
  `xcodegen/bin/xcodegen` (a universal arm64 and x86_64 binary) and
  `xcodegen/share/xcodegen/SettingPresets`, which the binary finds relative to
  itself.
- **Decision**: A new `scripts/install-xcodegen.sh` downloads that zip, verifies
  the checksum, and unpacks it into `target/tools/xcodegen-2.49.1/` (ignored), then
  prints the binary's path. The version and checksum live only in that script.
  `scripts/build-app.sh` calls it, so CI and contributors use the same binary and
  nobody needs Homebrew.
- **Rationale**: `AGENTS.md` requires tools installed in shell steps with locked
  versions and no new actions. One pin in one script avoids the three-place pin
  Node needs.
- **Alternatives considered**: `brew install xcodegen` (unpinned, the version
  drifts); the `xcodegen.artifactbundle.zip` through SwiftPM (adds a package
  manifest only for a tool); committing the `.xcodeproj` (rejected by the
  architecture and #3).

## R2: Keeping `probes` out of the app

- **Finding**: Bindings generated from a `probes` build declare `probeError` and
  `probePanic`, and the generated initializer checks every function's checksum
  symbol (for example `uniffi_cork_ffi_checksum_func_core_version`). Bindings and
  library must therefore come from the same feature set: bindings generated with
  `probes` can't link against a library built without it. Bindings generated
  without `probes` contain no probe code (0 matches in the spike).
- **Decision**: `scripts/build-corkkit.sh` takes `--probes` and builds **without**
  it by default. `scripts/test-corkkit.sh` and CI pass `--probes` for the `CorkKit`
  tests; `test-corkkit.sh` stops with a clear message if the generated bindings lack
  the probes. `scripts/build-app.sh` always runs `build-corkkit.sh` itself without
  `--probes` before building, so a probe build left behind by the tests can't reach
  the app (spec edge case, US3).
- **Rationale**: The release-safe build is the default, and the app build doesn't
  trust whatever is on disk. The cost is rebuilding `cork-ffi` (not its
  dependencies) when switching between tests and app builds.
- **Alternatives considered**: two output directories and two packages (the
  package's `binaryTarget` path is fixed, so this needs a second package);
  moving the probes to a separate crate (changes the UniFFI surface, which needs
  its own spec).

## R3: Proving no probes and no core in the extensions

- **Finding**: In the spike's Release build, `nm -a` on the app executable found
  `_uniffi_cork_ffi_fn_func_core_version` and no `uniffi_cork_ffi_*probe*` symbol.
  A plain search for `probe` gives false positives: Rust's standard library has
  `small_probe_read`. The four extension binaries had 0 `uniffi_cork_ffi`
  symbols and 0 `CorkKit` symbols (`7CorkKit` in Swift mangling). Debug builds also
  put the app's code in `cork.debug.dylib`.
- **Decision**: After building, `build-app.sh` scans **every Mach-O file** in the
  built `.app`. It fails if any contains a symbol matching
  `uniffi_cork_ffi_(fn|checksum)_func_probe_`, or if any extension binary contains
  `uniffi_cork_ffi` or `7CorkKit`. It also fails if the app contains no
  `uniffi_cork_ffi_fn_func_core_version`, so the check can't pass on an app that
  doesn't link the core at all (D2).
- **Rationale**: SC-003 and SC-004 then run in CI on every pull request, not only
  once by hand.

## R4: Extension targets and their entry points

- **Finding**: The spike built all four with XcodeGen 2.49.1:

  | Extension | XcodeGen type | Embedded in | Entry point |
  | --- | --- | --- | --- |
  | DeviceActivityMonitor | `app-extension` | `cork.app/PlugIns/` | `NSExtensionPointIdentifier` `com.apple.deviceactivity.monitor-extension`; principal class subclasses `DeviceActivityMonitor` |
  | ShieldConfiguration | `app-extension` | `cork.app/PlugIns/` | `com.apple.ManagedSettingsUI.shield-configuration-service`; subclasses `ShieldConfigurationDataSource` |
  | ShieldAction | `app-extension` | `cork.app/PlugIns/` | `com.apple.ManagedSettings.shield-action-service`; subclasses `ShieldActionDelegate` |
  | DeviceActivityReport | `extensionkit-extension` | `cork.app/Extensions/` | `EXAppExtensionAttributes.EXExtensionPointIdentifier` `com.apple.deviceactivityui.report-extension`; `@main` type conforming to `DeviceActivityReportExtension` |

- **Finding**: In Swift 6 language mode, a `DeviceActivityReportScene` whose
  `content` closure returns a SwiftUI view is inferred main-actor-isolated and
  fails to conform. Declaring the scene type `nonisolated` builds.
- **Decision**: Use those types and identifiers. Each extension's committed
  `Info.plist` holds only its extension keys; `GENERATE_INFOPLIST_FILE` adds the
  rest. Entitlements are committed `.entitlements` files referenced by
  `CODE_SIGN_ENTITLEMENTS`. XcodeGen generates neither, so the tree has no
  generated files besides the ignored project.
- **Found while implementing**: the report extension's `@main` also needs
  `import ExtensionKit`, or Swift warns that `main()` comes from a module the file
  doesn't import. XcodeGen's iOS preset sets `TARGETED_DEVICE_FAMILY` to "1,2" on
  each target, overriding the project-level value, so `project.yml` applies
  iPhone-only through a setting group on every target; the settings check (R6)
  caught it.
- **Stub behaviour (FR-007)**: the monitor overrides nothing; the shield
  configuration overrides nothing, so the system default shield is used; the
  shield action answers `.close` for apps, web domains, and categories; the report
  scene shows `EmptyView`.

## R5: Unsigned builds, architectures, and launching

- **Finding**: `CODE_SIGNING_ALLOWED=NO` builds succeed for `generic/platform=iOS
  Simulator` and `generic/platform=iOS`. The unsigned simulator build installs and
  launches with `xcrun simctl install` and `launch`: the linker's ad-hoc signature
  is enough on the simulator. With `CorkKit` linked, the app showed `cork` and the
  core version `0.1.0` (D2).
- **Finding**: The generic simulator destination also builds x86_64, but
  `CorkFFI.xcframework` has only `aarch64-apple-ios-sim`.
- **Decision**: `project.yml` sets `EXCLUDED_ARCHS[sdk=iphonesimulator*] = x86_64`,
  matching `build-corkkit.sh`'s Apple Silicon requirement. Builds pass
  `CODE_SIGNING_ALLOWED=NO`; unsigned builds don't embed entitlements, so FR-003 is
  checked from the generated build settings and the committed entitlements files
  (R6), and on device in #4.
- **Residual risk**: the spike used Xcode 27.3; CI uses Xcode 26.6. The first CI
  run confirms the same project builds there.

## R6: Checking identifiers, destinations, and entitlements

- **Decision**: `build-app.sh` runs `xcodebuild -project apple/cork.xcodeproj
  -alltargets -sdk iphonesimulator -showBuildSettings -json`, fails unless exactly the
  five targets in [data-model.md](data-model.md) appear, and fails unless every
  target reports its D1 `PRODUCT_BUNDLE_IDENTIFIER`,
  `IPHONEOS_DEPLOYMENT_TARGET` 26.5, `TARGETED_DEVICE_FAMILY` 1,
  `SUPPORTS_MACCATALYST` NO, and `SUPPORTS_MAC_DESIGNED_FOR_IPHONE_IPAD` NO. It also
  checks each target's entitlements file with `plutil` against the table in
  [data-model.md](data-model.md).
- **Rationale**: FR-003, FR-004, and SC-006 are then checked by CI on every pull
  request, and a hand edit in Xcode can't survive (the project is regenerated).

## R7: CI layout (D4) and destinations (D5)

- **Decision**: The `corkkit` job becomes `apple`, named `Apple`, with a 60-minute
  timeout. Steps: show toolchains; `build-corkkit.sh simulator --probes`;
  `test-corkkit.sh`; `build-app.sh all`, which builds the simulator and generic iOS
  device destinations. `CI Pass` `needs: [markdown, rust, apple]`; its name doesn't
  change, so `kafkade/github-infra` needs no change.
- **Rationale**: One runner sets up Xcode and Rust once. `build-app.sh` rebuilds
  only `cork-ffi` after the tests' build, because the dependencies are already
  compiled.
