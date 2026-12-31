#!/usr/bin/env bash
# Installs the pinned XcodeGen into target/tools/ (ignored by Git) and prints the
# binary's path. Reuses an existing copy only if its archive checksum matched.
set -euo pipefail

VERSION=2.49.1
SHA256=85a9fc411a8d0c1679093b9cd56f6cc4d6b360758eb8a0819cc730e10730f63b
URL="https://github.com/yonaskolb/XcodeGen/releases/download/${VERSION}/xcodegen.zip"

if [[ "$(uname -s)" != Darwin ]]; then
  printf 'XcodeGen %s needs macOS.\n' "$VERSION" >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$ROOT/target/tools/xcodegen-$VERSION"
BIN="$DEST/xcodegen/bin/xcodegen"
STAMP="$DEST/.verified"

# The stamp records the binary's hash at install time, so a changed or truncated
# binary is replaced rather than trusted.
if [[ -x "$BIN" && -f "$STAMP" ]] &&
  [[ "$(shasum -a 256 "$BIN" | cut -d' ' -f1)" == "$(cat "$STAMP")" ]]; then
  printf '%s\n' "$BIN"
  exit 0
fi

rm -rf "$DEST"
mkdir -p "$DEST"
ARCHIVE="$DEST/xcodegen.zip"
if ! curl -fsSL --retry 3 -o "$ARCHIVE" "$URL"; then
  printf 'Could not download XcodeGen %s from %s.\n' "$VERSION" "$URL" >&2
  rm -rf "$DEST"
  exit 1
fi
if ! printf '%s  %s\n' "$SHA256" "$ARCHIVE" | shasum -a 256 -c - >/dev/null 2>&1; then
  printf 'XcodeGen %s failed its checksum check; expected SHA-256 %s.\n' "$VERSION" "$SHA256" >&2
  rm -rf "$DEST"
  exit 1
fi
unzip -q "$ARCHIVE" -d "$DEST"
rm "$ARCHIVE"
shasum -a 256 "$BIN" | cut -d' ' -f1 >"$STAMP"
printf '%s\n' "$BIN"
