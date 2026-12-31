# Contract: project definition and targets

The committed files that define the project, and what each must contain. Values come
from [data-model.md](../data-model.md); the reasons from [research.md](../research.md).

## Files

```text
apple/
├── project.yml                         # XcodeGen; generates apple/cork.xcodeproj (ignored)
├── CorkKit/                            # unchanged package; linked by the app only
├── cork/
│   ├── CorkApp.swift                   # @main App; placeholder view (D2)
│   └── cork.entitlements
├── CorkMonitor/
│   ├── MonitorExtension.swift          # DeviceActivityMonitor subclass, no overrides
│   ├── Info.plist                      # NSExtension keys only
│   └── CorkMonitor.entitlements
├── CorkShieldConfiguration/
│   ├── ShieldConfigurationExtension.swift  # ShieldConfigurationDataSource subclass, no overrides
│   ├── Info.plist
│   └── CorkShieldConfiguration.entitlements
├── CorkShieldAction/
│   ├── ShieldActionExtension.swift     # ShieldActionDelegate; always .close
│   ├── Info.plist
│   └── CorkShieldAction.entitlements
└── CorkReport/
    ├── ReportExtension.swift           # @main DeviceActivityReportExtension; nonisolated empty scene
    ├── Info.plist                      # EXAppExtensionAttributes only
    └── CorkReport.entitlements
```

## `project.yml`

- `name: cork`; project-level settings from the data model's shared table.
- `packages: CorkKit: path: CorkKit`.
- Target `cork`: `type: application`, `platform: iOS`, dependencies on the
  `CorkKit` package and the four extension targets (embedded), and
  `INFOPLIST_KEY_CFBundleDisplayName: cork`.
- Targets `CorkMonitor`, `CorkShieldConfiguration`, `CorkShieldAction`:
  `type: app-extension`. Target `CorkReport`: `type: extensionkit-extension`.
- Every target: `PRODUCT_BUNDLE_IDENTIFIER` from the data model,
  `CODE_SIGN_ENTITLEMENTS` pointing at its file, `GENERATE_INFOPLIST_FILE: YES`,
  and, for extensions, `INFOPLIST_FILE` pointing at its committed `Info.plist`.
- No `DEVELOPMENT_TEAM`, provisioning profile, or signing identity (FR-013). #4
  adds signing through an ignored local file.
- No `supportedDestinations` beyond iOS; no macOS, Catalyst, or visionOS.

## Extension keys

| Target | `Info.plist` key | Value |
| --- | --- | --- |
| `CorkMonitor` | `NSExtension.NSExtensionPointIdentifier` | `com.apple.deviceactivity.monitor-extension` |
| | `NSExtension.NSExtensionPrincipalClass` | `$(PRODUCT_MODULE_NAME).MonitorExtension` |
| `CorkShieldConfiguration` | `NSExtension.NSExtensionPointIdentifier` | `com.apple.ManagedSettingsUI.shield-configuration-service` |
| | `NSExtension.NSExtensionPrincipalClass` | `$(PRODUCT_MODULE_NAME).ShieldConfigurationExtension` |
| `CorkShieldAction` | `NSExtension.NSExtensionPointIdentifier` | `com.apple.ManagedSettings.shield-action-service` |
| | `NSExtension.NSExtensionPrincipalClass` | `$(PRODUCT_MODULE_NAME).ShieldActionExtension` |
| `CorkReport` | `EXAppExtensionAttributes.EXExtensionPointIdentifier` | `com.apple.deviceactivityui.report-extension` |

## Behaviour of the stubs (FR-007)

| Target | Does | Never does |
| --- | --- | --- |
| `CorkMonitor` | Inherits every callback's default (nothing) | Touch a `ManagedSettingsStore`, read or write the App Group, log |
| `CorkShieldConfiguration` | Inherits the default, so the system shield is shown | Read the App Group, log |
| `CorkShieldAction` | Calls `completionHandler(.close)` for application, web domain, and category tokens | Return `.none` or `.defer`, open the app, write the App Group |
| `CorkReport` | Shows `EmptyView` for a single context | Write anything anywhere, log |

## The app (D2)

- One SwiftUI view shows `cork` and, once `CorkCore().version()` returns, the
  version. If it throws, the view shows "Something isn't working right now. Restarting
  cork may help." instead; nothing is logged.
- No FamilyControls authorization request, no ManagedSettings or DeviceActivity
  use, no network, no App Group reads or writes.
