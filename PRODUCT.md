# cork

## Platform

ios (macOS in a later stage)

## Stack

SwiftUI and Apple's Screen Time frameworks (FamilyControls, ManagedSettings,
DeviceActivity, ManagedSettingsUI) with a Rust core through UniFFI-generated Swift
bindings. Local SQLite for session history. No server.

## Users

People who want their phone to help them focus rather than pull them away: first the
maintainer, as a personal daily driver; later anyone, free on the App Store. The
source is public and MIT-licensed at `kafkade/cork`.

## Product purpose

Put space between an impulse and a distracting app. Block chosen apps and websites
during focus sessions and on schedules, ask for a breath and an intention before a
chosen app opens, run Pomodoro cycles that block during work, and show honestly
where the day's screen time went. Success: the maintainer uses it every day for a
week without being stranded by a block and opens distracting apps less often.

## Positioning

A Screen Time alternative that is calm, private, free, and open source. Compared
with Opal, Jomo, and one sec: no subscription, no account, no tracking, no
gamified pressure, and a focus timer built in. cork is a working name, not a
cleared trademark or reserved App Store title.

## Privacy promise (draft, not approved)

> cork runs entirely on your iPhone. There is no account and no server. Apple gives
> the cork app only opaque tokens for the apps you choose, and your usage report is
> drawn inside a sandbox the app cannot read from. cork never sends your focus
> history anywhere; like other app data, it is included in your iPhone's own backups.

## Operating context

Quick, interruptible use: starting a session in two taps, meeting a shield
mid-impulse, and glancing at a Live Activity while working. The app must work when
it is not running: shields and schedules are enforced by the system.

## Capabilities and constraints

- Blocking on iPhone uses only Apple's Screen Time APIs. They need the user's
  Screen Time authorization, which the user can revoke in Settings at any time;
  cork must handle that calmly.
- Apple gives the app opaque tokens, not app names or usage figures.
- Short timing is approximate in the background: Apple's activity intervals are at
  least 15 minutes and end callbacks run when the device is in use, not at an exact
  second ([docs/concept.md](docs/concept.md#platform-mechanics-and-limits)).
- Distribution through TestFlight and the App Store needs Apple's approval of the
  Family Controls entitlement for the app and each extension.

## Brand commitments

- The name is lowercase everywhere, with the endorsement line **by kafkade**.
- The mark follows the kafkade app system: a flat glyph on one tile colour with the
  ember dot doing a job in the mark.
- Interface text uses system fonts; the brand faces are for the wordmark and
  marketing.
