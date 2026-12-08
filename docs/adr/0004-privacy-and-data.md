# ADR 0004: Privacy and data

Status: Proposed. Date: 2026-12-07.

## Decision

- No account, server, analytics, crash reporting, advertising, or third-party SDKs.
- The cork app stores Apple's opaque tokens, never app names it could read. (Apple's
  report extension can show names, inside its sandbox.)
- Usage data stays inside the DeviceActivityReport extension. It is never copied
  to the App Group, app storage, logs, or the Rust core.
- cork never transmits session history (sessions, cycles, intentions typed at a
  pause). Export arrives in Beta as an explicit action. Like other app data, history
  and the policy snapshot are included in the user's own device or iCloud backups
  unless excluded; the docs say so rather than claiming the data never leaves the
  device.
- Logs contain no tokens, intentions, or schedules' contents.

## Open questions

- Whether history is encrypted at rest with SQLCipher (as in rook) or relies on iOS
  data protection. Intentions are free text and could be personal; the decision is
  needed before history ships.
- Whether to exclude history from iCloud Backup (rook excludes its working store and
  relies on portable backups instead).
