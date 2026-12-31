#!/usr/bin/env bash
# Generates apple/cork.xcodeproj with the pinned XcodeGen and builds the cork app and
# its four extensions unsigned (specs/002-ios-app-project). It always rebuilds the
# core without the test-only probes first, so a probe build left by the CorkKit tests
# can't reach the app (ADR 0007). Everything it writes is ignored by Git.
#   simulator (default): the iOS simulator (Release and Debug)
#   all: also a generic iOS device (Release)
set -euo pipefail

MODE="${1:-simulator}"
case "$MODE" in
  simulator|all) ;;
  *) printf 'Usage: bash scripts/build-app.sh [simulator|all]\n' >&2; exit 2 ;;
esac
if [[ "$(uname -s)" != Darwin || "$(uname -m)" != arm64 ]]; then
  printf 'App builds need Apple Silicon macOS with Xcode and the iOS 26.5 SDK.\n' >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PROJECT=apple/cork.xcodeproj
DERIVED=target/app

XCODEGEN="$(bash scripts/install-xcodegen.sh)"
bash scripts/build-corkkit.sh "$MODE"
"$XCODEGEN" generate --spec apple/project.yml --quiet

# Every target must report its permanent identifier (ADR 0008), iOS 26.5, iPhone
# only, no Mac destination, and exactly its entitlements (data-model.md).
mkdir -p "$DERIVED"
SETTINGS="$DERIVED/settings.json"
xcodebuild -project "$PROJECT" -alltargets -sdk iphonesimulator \
  -showBuildSettings -json >"$SETTINGS"
python3 - "$SETTINGS" <<'PY'
import json, plistlib, sys

GROUP = {"com.apple.developer.family-controls": True,
         "com.apple.security.application-groups": ["group.com.kafkade.cork"]}
EXPECTED = {
    "cork": ("com.kafkade.cork", GROUP),
    "CorkMonitor": ("com.kafkade.cork.monitor", GROUP),
    "CorkShieldConfiguration": ("com.kafkade.cork.shield", GROUP),
    "CorkShieldAction": ("com.kafkade.cork.shield-action", GROUP),
    "CorkReport": ("com.kafkade.cork.report",
                   {"com.apple.developer.family-controls": True}),
}
SHARED = {
    "IPHONEOS_DEPLOYMENT_TARGET": "26.5",
    "TARGETED_DEVICE_FAMILY": "1",
    "SUPPORTS_MACCATALYST": "NO",
    "SUPPORTS_MAC_DESIGNED_FOR_IPHONE_IPAD": "NO",
}

targets = {}
for entry in json.load(open(sys.argv[1])):
    targets.setdefault(entry["target"], entry["buildSettings"])
errors = []
if set(targets) != set(EXPECTED):
    errors.append(f"targets are {sorted(targets)}, expected {sorted(EXPECTED)}")
for name, (identifier, entitlements) in EXPECTED.items():
    settings = targets.get(name)
    if settings is None:
        continue
    if settings.get("PRODUCT_BUNDLE_IDENTIFIER") != identifier:
        errors.append(f"{name}: bundle identifier {settings.get('PRODUCT_BUNDLE_IDENTIFIER')}, expected {identifier}")
    for key, value in SHARED.items():
        if settings.get(key) != value:
            errors.append(f"{name}: {key} is {settings.get(key)!r}, expected {value!r}")
    path = settings.get("CODE_SIGN_ENTITLEMENTS", "")
    try:
        with open(f"apple/{path}", "rb") as f:
            actual = plistlib.load(f)
    except (OSError, plistlib.InvalidFileException):
        errors.append(f"{name}: can't read entitlements file {path!r}")
        continue
    if actual != entitlements:
        errors.append(f"{name}: entitlements {actual}, expected {entitlements}")
if errors:
    print("Project settings check failed:", *errors, sep="\n  ", file=sys.stderr)
    sys.exit(1)
print("Project settings check passed: 5 targets, identifiers, iOS 26.5, iPhone only, entitlements.")
PY

# Release for each destination; Debug for the simulator too, so the Debug-only
# device proof screen (#4) is compiled on every build.
BUILDS=("Release|generic/platform=iOS Simulator|Release-iphonesimulator"
  "Debug|generic/platform=iOS Simulator|Debug-iphonesimulator")
if [[ "$MODE" == all ]]; then
  BUILDS+=("Release|generic/platform=iOS|Release-iphoneos")
fi
for build in "${BUILDS[@]}"; do
  IFS='|' read -r configuration destination products <<<"$build"
  xcodebuild -project "$PROJECT" -scheme cork -configuration "$configuration" \
    -destination "$destination" -derivedDataPath "$DERIVED" \
    CODE_SIGNING_ALLOWED=NO build -quiet
  app="$DERIVED/Build/Products/$products/cork.app"
  bash scripts/check-app-bundle.sh "$app"
  # The device proof screen must never reach a Release build.
  if [[ "$configuration" == Release ]] &&
    grep -q DeviceProof <<<"$(nm -a "$app/cork" 2>/dev/null || true)"; then
    printf '%s contains the Debug-only device proof screen.\n' "$app" >&2
    exit 1
  fi
  printf 'Built %s\n' "$app"
done
