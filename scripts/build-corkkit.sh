#!/usr/bin/env bash
# Builds cork-ffi for iOS, generates CorkKit's Swift bindings, and assembles
# CorkFFI.xcframework. Everything it writes is generated and ignored by Git.
set -euo pipefail

MODE="${1:-simulator}"
case "$MODE" in
  simulator|all) ;;
  *) printf 'Usage: bash scripts/build-corkkit.sh [simulator|all]\n' >&2; exit 2 ;;
esac
if [[ "$(uname -s)" != Darwin || "$(uname -m)" != arm64 ]]; then
  printf 'CorkKit builds need Apple Silicon macOS with Xcode and the iOS 26.5 SDK.\n' >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export IPHONEOS_DEPLOYMENT_TARGET=26.5
# The probes feature exports test-only calls; the app build (#3) leaves it off.
FEATURES=probes
KIT=apple/CorkKit
GENERATED="$KIT/Sources/CorkKit/Generated"
HEADERS=target/corkkit/headers
XCFRAMEWORK="$KIT/CorkFFI.xcframework"

# Bindings come from a host build; CorkKit itself targets iOS only.
cargo build --locked --release -p cork-ffi --features "$FEATURES"
rm -rf "$GENERATED" "$HEADERS"
mkdir -p "$GENERATED" "$HEADERS"
cargo run --locked --quiet -p cork-ffi --features "bindgen,$FEATURES" --bin uniffi-bindgen -- \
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
  cargo build --locked --release -p cork-ffi --features "$FEATURES" --target "$target"
  LIBRARIES+=(-library "target/$target/release/libcork_ffi.a" -headers "$HEADERS")
done

rm -rf "$XCFRAMEWORK"
xcodebuild -create-xcframework "${LIBRARIES[@]}" -output "$XCFRAMEWORK" >/dev/null
printf 'CorkKit bindings and %s generated (%s).\n' "$XCFRAMEWORK" "$MODE"
