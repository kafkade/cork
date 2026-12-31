#!/usr/bin/env bash
# Checks a built cork.app (specs/002-ios-app-project, research R3):
# - no binary contains cork-ffi's test-only probe exports (ADR 0007);
# - no extension contains the core or CorkKit (ADR 0003);
# - the app does contain the core, so the check can't pass on an app that skips it.
# Every Mach-O file in the bundle is scanned, including Debug's cork.debug.dylib.
set -euo pipefail

if [[ $# -ne 1 || ! -d "$1" ]]; then
  printf 'Usage: bash scripts/check-app-bundle.sh <path/to/cork.app>\n' >&2
  exit 2
fi
APP="${1%/}"

# A bare "probe" also matches Rust's standard library (small_probe_read).
PROBE='uniffi_cork_ffi_(fn|checksum)_func_probe_'
CORE='uniffi_cork_ffi|7CorkKit'
failures=0
core_found=0

while IFS= read -r -d '' file; do
  file -b "$file" | grep -q '^Mach-O' || continue
  symbols="$(nm -a "$file" 2>/dev/null || true)"
  relative="${file#"$APP"/}"
  if probes="$(grep -E "$PROBE" <<<"$symbols")"; then
    printf '%s contains test-only probe symbols:\n%s\n' "$relative" "$probes" >&2
    failures=1
  fi
  case "$relative" in
    PlugIns/*|Extensions/*)
      core="$(grep -E "$CORE" <<<"$symbols" || true)"
      if [[ -n "$core" ]]; then
        printf '%s is an extension but contains the core or CorkKit:\n%s\n' "$relative" "$(head -5 <<<"$core")" >&2
        failures=1
      fi
      ;;
    *)
      if grep -q 'uniffi_cork_ffi_fn_func_core_version' <<<"$symbols"; then
        core_found=1
      fi
      ;;
  esac
done < <(find "$APP" -type f -print0)

if [[ "$core_found" == 0 ]]; then
  printf '%s does not contain the core (uniffi_cork_ffi_fn_func_core_version).\n' "$APP" >&2
  failures=1
fi
if [[ "$failures" == 1 ]]; then
  exit 1
fi
printf 'Bundle check passed for %s: no probe symbols; extensions without the core.\n' "$APP"
