# ADR 0008: Bundle identifiers and App Group

Status: Accepted. Date: 2026-12-31.

## Context

cork's iPhone app ships with four Screen Time extensions
([architecture](../architecture.md)) that share one App Group. iOS ties an app's
data, its extensions, its App Group container, and Apple's approval of the Family
Controls distribution entitlement (#5) to these identifiers. Once a build has been
installed or submitted, changing an identifier makes a new app: data in the old
container is unreachable and the entitlement request starts over.

kafkade's other apps use `com.kafkade.<app>` for the app and
`group.com.kafkade.<app>` for the App Group.

## Decision

| Target | Identifier |
| --- | --- |
| App | `com.kafkade.cork` |
| DeviceActivityMonitor extension | `com.kafkade.cork.monitor` |
| ShieldConfiguration extension | `com.kafkade.cork.shield` |
| ShieldAction extension | `com.kafkade.cork.shield-action` |
| DeviceActivityReport extension | `com.kafkade.cork.report` |
| App Group | `group.com.kafkade.cork` |

- These identifiers are permanent. Later targets (for example a widget or Live
  Activity extension) add one segment under `com.kafkade.cork`, and a Mac app gets
  its own decision when that stage starts.
- The App Group is on the app, the monitor, and both shield extensions. The report
  extension is left out, so usage data can't reach the shared container (N-02,
  [ADR 0004](0004-privacy-and-data.md)). Adding it later needs a new decision.
- The names are covered by the [names policy](../../TRADEMARKS.md): a changed
  version that is distributed must use its own identifiers.

## Consequences

- #4 registers these identifiers with Apple under development signing, and #5 asks
  for the distribution entitlement for each of them.
- The display name and the identifiers are independent; renaming what users see
  doesn't change them.
- Extensions that need shared data from the app read it from
  `group.com.kafkade.cork`; the report extension can't, by design.
