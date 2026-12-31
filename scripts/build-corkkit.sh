#!/usr/bin/env bash
# Builds cork-ffi for iOS, generates CorkKit's Swift bindings, and assembles
# CorkFFI.xcframework. Everything it writes is generated and ignored by Git.
# --probes adds the test-only exports the CorkKit tests need; app builds never use
# it (ADR 0007).
set -euo pipefail

usage() {
  printf 'Usage: bash scripts/build-corkkit.sh [simulator|all] [--probes]\n' >&2
  exit 2
}
MODE=simulator
PROBES=0
for arg in "$@"; do
  case "$arg" in
    simulator|all) MODE="$arg" ;;
    --probes) PROBES=1 ;;
    *) usage ;;
  esac
done
if [[ "$(uname -s)" != Darwin || "$(uname -m)" != arm64 ]]; then
  printf 'CorkKit builds need Apple Silicon macOS with Xcode and the iOS 26.5 SDK.\n' >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export IPHONEOS_DEPLOYMENT_TARGET=26.5
FEATURE_ARGS=()
BINDGEN_FEATURES=bindgen
if [[ "$PROBES" == 1 ]]; then
  FEATURE_ARGS=(--features probes)
  BINDGEN_FEATURES=bindgen,probes
fi
KIT=apple/CorkKit
GENERATED="$KIT/Sources/CorkKit/Generated"
HEADERS=target/corkkit/headers
XCFRAMEWORK="$KIT/CorkFFI.xcframework"

# Bindings come from a host build; CorkKit itself targets iOS only.
cargo build --locked --release -p cork-ffi ${FEATURE_ARGS[@]+"${FEATURE_ARGS[@]}"}
rm -rf "$GENERATED" "$HEADERS"
mkdir -p "$GENERATED" "$HEADERS"
cargo run --locked --quiet -p cork-ffi --features "$BINDGEN_FEATURES" --bin uniffi-bindgen -- \
  generate --library target/release/libcork_ffi.dylib --language swift \
  --out-dir "$GENERATED"
cp "$GENERATED/CorkFFI.h" "$HEADERS/"
cp "$GENERATED/CorkFFI.modulemap" "$HEADERS/module.modulemap"

TARGETS=(aarch64-apple-ios-sim)
if [[ "$MODE" == all ]]; then
  TARGETS+=(aarch64-apple-ios)
fi
LIBRARIES=()
for target in "${TARGETS[@]}"; do
  cargo build --locked --release -p cork-ffi ${FEATURE_ARGS[@]+"${FEATURE_ARGS[@]}"} --target "$target"
  LIBRARIES+=(-library "target/$target/release/libcork_ffi.a" -headers "$HEADERS")
done

rm -rf "$XCFRAMEWORK"
xcodebuild -create-xcframework "${LIBRARIES[@]}" -output "$XCFRAMEWORK" >/dev/null
FLAVOUR=app
[[ "$PROBES" == 1 ]] && FLAVOUR="tests, with probes"
printf 'CorkKit bindings and %s generated (%s; %s).\n' "$XCFRAMEWORK" "$MODE" "$FLAVOUR"
