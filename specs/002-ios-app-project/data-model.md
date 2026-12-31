# Data model: iPhone app project with four Screen Time extensions

Nothing in this feature is persisted at runtime. The "data" is the project's fixed
shape: targets, permanent identifiers, entitlements, and the two build flavours of
the core. [contracts/project.md](contracts/project.md) gives the exact files and
keys; [contracts/build-and-ci.md](contracts/build-and-ci.md) the commands.

## Targets

| Target | Kind | Bundle identifier (D1, permanent) | Source folder | Links `CorkKit` |
| --- | --- | --- | --- | --- |
| `cork` | App | `com.kafkade.cork` | `apple/cork/` | Yes (probe-free) |
| `CorkMonitor` | DeviceActivityMonitor extension | `com.kafkade.cork.monitor` | `apple/CorkMonitor/` | No |
| `CorkShieldConfiguration` | ShieldConfiguration extension | `com.kafkade.cork.shield` | `apple/CorkShieldConfiguration/` | No |
| `CorkShieldAction` | ShieldAction extension | `com.kafkade.cork.shield-action` | `apple/CorkShieldAction/` | No |
| `CorkReport` | DeviceActivityReport extension (ExtensionKit) | `com.kafkade.cork.report` | `apple/CorkReport/` | No |

Rules:

- Every extension identifier is the app's identifier plus one segment, as iOS
  requires for embedded extensions.
- Identifiers never change once Apple has seen them (#4 registers them). A changed
  identifier is a new app to iOS and to Apple's entitlement approval (#5).
- Display name: `cork` (lowercase) for the app; extensions aren't shown to users.

## Entitlements

| Target | `com.apple.developer.family-controls` | `com.apple.security.application-groups` |
| --- | --- | --- |
| `cork` | `true` | `[group.com.kafkade.cork]` |
| `CorkMonitor` | `true` | `[group.com.kafkade.cork]` |
| `CorkShieldConfiguration` | `true` | `[group.com.kafkade.cork]` |
| `CorkShieldAction` | `true` | `[group.com.kafkade.cork]` |
| `CorkReport` | `true` | none (D3: keeps usage data out of the shared container, N-02) |

No other entitlement (network client and server, keychain groups, iCloud) is
added. Unsigned builds don't embed these; #4 proves them on device.

## Build settings shared by every target

| Setting | Value | Why |
| --- | --- | --- |
| `IPHONEOS_DEPLOYMENT_TARGET` | `26.5` | `.openParentalControlsApp` (architecture) |
| `TARGETED_DEVICE_FAMILY` | `1` | iPhone only (N-10) |
| `SUPPORTS_MACCATALYST` | `NO` | No Mac destination (N-10) |
| `SUPPORTS_MAC_DESIGNED_FOR_IPHONE_IPAD` | `NO` | No Mac destination (N-10) |
| `EXCLUDED_ARCHS[sdk=iphonesimulator*]` | `x86_64` | The core has only an arm64 simulator slice ([R5](research.md#r5-unsigned-builds-architectures-and-launching)) |
| `SWIFT_VERSION` | `6.0` | Same language mode as `CorkKit` |
| `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` | `0.1.0` / `1` | Matches the workspace version; releases bump it |

## Core build flavours

| Flavour | Made by | `cork-ffi` features | Used by |
| --- | --- | --- | --- |
| App (default) | `build-corkkit.sh` without `--probes`, always rerun by `build-app.sh` | none | The app |
| Test | `build-corkkit.sh --probes` | `probes` | `CorkKit` tests only |

Both write the same ignored paths (`Generated/`, `CorkFFI.xcframework`). Bindings
and library always come from one run, so they can't disagree
([R2](research.md#r2-keeping-probes-out-of-the-app)).

## Placeholder app state (D2)

| State | Shown | When |
| --- | --- | --- |
| Loading | `cork` | Before the core answers |
| Ready | `cork` and the core version (for example `0.1.0`) | `CorkCore().version()` returned |
| Core unavailable | `cork` and "Something isn't working right now. Restarting cork may help." | `CorkCore().version()` threw |

The app requests no authorization and touches no Screen Time API.
