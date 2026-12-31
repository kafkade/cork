#!/usr/bin/env bash
# Runs the CorkKit tests on an iOS 26.5 simulator. Run
# `bash scripts/build-corkkit.sh simulator --probes` first: the tests call the
# test-only probes. CORK_SIMULATOR picks the simulator by name (default: iPhone 17 Pro).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../apple/CorkKit"
if ! grep -q 'func probePanic' Sources/CorkKit/Generated/CorkKit.swift 2>/dev/null; then
  printf 'The CorkKit tests need the probes: run "bash scripts/build-corkkit.sh simulator --probes" first.\n' >&2
  exit 2
fi
DESTINATION="platform=iOS Simulator,name=${CORK_SIMULATOR:-iPhone 17 Pro},OS=26.5"
# A panic disables the core for the rest of the process (ADR 0007), so the panic
# tests run last, in their own pass.
xcodebuild test -scheme CorkKit -destination "$DESTINATION" \
  -skip-testing:CorkKitTests/CorkCorePanicTests
xcodebuild test-without-building -scheme CorkKit -destination "$DESTINATION" \
  -only-testing:CorkKitTests/CorkCorePanicTests
