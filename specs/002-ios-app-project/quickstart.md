# Quickstart: validate the iPhone app project

Runnable checks that prove the feature works end to end. Commands are defined in
[contracts/build-and-ci.md](contracts/build-and-ci.md); the targets in
[contracts/project.md](contracts/project.md).

## Prerequisites

- Apple Silicon macOS, Xcode with the iOS 26.5 simulator runtime, and rustup.
- A dedicated simulator, so other kafkade projects don't interfere:

  ```sh
  xcrun simctl create "cork iPhone 17 Pro" "iPhone 17 Pro" com.apple.CoreSimulator.SimRuntime.iOS-26-5
  ```

- No Homebrew XcodeGen is needed: the build downloads the pinned one.

## 1. Build the app and its extensions (SC-001)

```sh
bash scripts/build-app.sh            # simulator
bash scripts/build-app.sh all        # simulator and an unsigned device build
```

Expected: exit 0. The output lists the checks that passed (identifiers, iOS 26.5,
iPhone only, no Mac destination, entitlements, no probe symbols, no core in the
extensions) and the path of each `cork.app`.

## 2. Launch on the simulator (SC-002)

```sh
SIM="cork iPhone 17 Pro"
APP=target/app/Build/Products/Release-iphonesimulator/cork.app
xcrun simctl boot "$SIM"; xcrun simctl bootstatus "$SIM" -b
xcrun simctl install "$SIM" "$APP"
xcrun simctl launch "$SIM" com.kafkade.cork
xcrun simctl io "$SIM" screenshot /tmp/cork-placeholder.png
```

Expected: the app stays running and the screenshot shows `cork` and the core
version, `0.1.0`. Clean up with `xcrun simctl uninstall "$SIM" com.kafkade.cork`
and `xcrun simctl shutdown "$SIM"`.

## 3. A stale probe build can't reach the app (SC-003)

```sh
bash scripts/build-corkkit.sh simulator --probes
bash scripts/build-app.sh
```

Expected: `build-app.sh` rebuilds the core without probes and its symbol check
passes.

To see the check catch a probe build, build the app by hand against a `--probes`
core, skipping `build-app.sh`'s rebuild, then scan it:

```sh
bash scripts/build-corkkit.sh simulator --probes
"$(bash scripts/install-xcodegen.sh)" generate --spec apple/project.yml
xcodebuild -project apple/cork.xcodeproj -scheme cork -configuration Release \
  -destination 'generic/platform=iOS Simulator' -derivedDataPath target/app-probes \
  CODE_SIGNING_ALLOWED=NO build -quiet
bash scripts/check-app-bundle.sh target/app-probes/Build/Products/Release-iphonesimulator/cork.app
```

Expected: `check-app-bundle.sh` exits non-zero and names the `probe` symbols.
Remove `target/app-probes` afterwards.

## 4. The `CorkKit` tests still use the probes

```sh
bash scripts/build-corkkit.sh simulator --probes
CORK_SIMULATOR="cork iPhone 17 Pro" bash scripts/test-corkkit.sh
```

Expected: all `CorkKit` tests pass. Running `test-corkkit.sh` after a build without
`--probes` stops with a message naming the command above.

## 5. CI (SC-005)

On the pull request, the `Apple` job runs the `CorkKit` tests and
`build-app.sh all`, and `CI Pass` needs it. Locally, a broken extension (for
example a syntax error in `MonitorExtension.swift`) makes `build-app.sh` exit
non-zero, which fails `Apple` and therefore `CI Pass`.

## 6. Nothing generated is committed (SC-006)

```sh
git status --short
```

Expected: no `apple/cork.xcodeproj`, `target/`, or `CorkKit` generated files.
