#!/usr/bin/env bash
# Builds the Debug app with development signing and installs and launches it on a
# connected iPhone, for the device proof (#4) and later on-device checks.
#   CORK_TEAM_ID (required): your Apple Developer team ID. Keep it in your shell,
#     never in the repository.
#   CORK_DEVICE (optional): the iPhone's name or identifier; default: the only
#     connected iPhone.
# Needs Apple Silicon macOS, Xcode signed in to that team, and an iPhone with
# Developer Mode on, paired with this Mac. Family Controls needs a paid team; a free
# Personal Team can't sign it.
set -euo pipefail

if [[ "$(uname -s)" != Darwin || "$(uname -m)" != arm64 ]]; then
  printf 'Device builds need Apple Silicon macOS with Xcode.\n' >&2
  exit 2
fi
if [[ -z "${CORK_TEAM_ID:-}" ]]; then
  printf 'Set CORK_TEAM_ID to your Apple Developer team ID (in your shell, not in the repository).\n' >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PROJECT=apple/cork.xcodeproj
DERIVED=target/device
DEVICES_JSON="$DERIVED/devices.json"
mkdir -p "$DERIVED"

xcrun devicectl list devices --json-output "$DEVICES_JSON" >/dev/null
DEVICE="$(python3 - "$DEVICES_JSON" "${CORK_DEVICE:-}" <<'PY'
import json, sys

def describe(d):
    hw, props = d["hardwareProperties"], d["deviceProperties"]
    return (f'{props.get("name", "?")} ({hw.get("marketingName", "iPhone")}, '
            f'iOS {props.get("osVersionNumber", "?")}, {d["identifier"]})')

wanted = sys.argv[2]
phones = [
    d for d in json.load(open(sys.argv[1]))["result"]["devices"]
    if d["hardwareProperties"].get("reality") == "physical"
    and d["hardwareProperties"].get("deviceType") == "iPhone"
]
if wanted:
    phones = [d for d in phones
              if wanted in (d["identifier"], d["deviceProperties"].get("name"))]
# Old pairings stay listed as "unavailable"; skip them unless asked for by identifier.
available = [d for d in phones
             if d["connectionProperties"].get("tunnelState") != "unavailable"
             or wanted == d["identifier"]]
if len(available) != 1:
    found = "".join(f"\n  {describe(d)}" for d in phones)
    hint = "\nSet CORK_DEVICE to one identifier." if len(available) > 1 else ""
    print(f"Found {len(available)} available iPhones.{found}{hint}", file=sys.stderr)
    sys.exit(1)
phone = available[0]
if phone["deviceProperties"].get("developerModeStatus") != "enabled":
    print(f"Turn on Developer Mode on {describe(phone)}: Settings > Privacy & Security "
          "> Developer Mode, then restart it.", file=sys.stderr)
    sys.exit(1)
print(phone["identifier"])
PY
)"

XCODEGEN="$(bash scripts/install-xcodegen.sh)"
bash scripts/build-corkkit.sh all
"$XCODEGEN" generate --spec apple/project.yml --quiet

xcodebuild -project "$PROJECT" -scheme cork -configuration Debug \
  -destination "generic/platform=iOS" -derivedDataPath "$DERIVED" \
  -allowProvisioningUpdates DEVELOPMENT_TEAM="$CORK_TEAM_ID" CODE_SIGN_STYLE=Automatic \
  build -quiet
APP="$DERIVED/Build/Products/Debug-iphoneos/cork.app"
bash scripts/check-app-bundle.sh "$APP"

xcrun devicectl device install app --device "$DEVICE" "$APP"
xcrun devicectl device process launch --device "$DEVICE" com.kafkade.cork
printf 'Launched cork on %s. Open "Device proof" from the top bar.\n' "$DEVICE"
