# Roadmap

Stages follow [ADR 0001](adr/0001-release-stages-and-roadmap.md) (Accepted). Each
stage is a GitHub milestone with an ordered tracking issue, and each item below is one
PR-sized issue. GitHub is the source of truth for status; this file is a summary.

## Alpha: Daily driver

Personal daily use on the maintainer's iPhone with development signing. The order
proves the risky platform behaviour on a real device before building features on it.

[Milestone](https://github.com/kafkade/cork/milestone/1) · tracking issue [#26](https://github.com/kafkade/cork/issues/26) · scope and requirement IDs in [release-alpha.md](release-alpha.md) (draft)

### Foundations and device proof

1. [#2](https://github.com/kafkade/cork/issues/2) Rust workspace (`cork-core`), UniFFI bindings, `CorkKit`, and CI for Rust
   and an unsigned simulator build.
2. [#3](https://github.com/kafkade/cork/issues/3) XcodeGen project: the app, four Screen Time extensions, App Group, Family
   Controls capability, bundle identifiers decided (ADR).
3. [#4](https://github.com/kafkade/cork/issues/4) Device proof: development signing on the maintainer's iPhone, individual
   authorization, one group from the picker, one shield applied and cleared, and
   **Stop all**.
4. [#5](https://github.com/kafkade/cork/issues/5) Request the Family Controls distribution entitlement for the app and each
   extension (runs in parallel; doesn't block alpha).

### Spikes (on device, results recorded in the issue)

1. [#6](https://github.com/kafkade/cork/issues/6) Short phases: a 25-minute session and a 5-minute break ending in the background
   via warning times and reconciliation; measure the error.
2. [#7](https://github.com/kafkade/cork/issues/7) Pause handoff: shield button writes a single-use request to the App Group, then
   `.openParentalControlsApp` opens the pause screen; a pass lifts one individually
   chosen app's shield, and the monitor restores it from a precompiled state when the
   pass expires with cork not running.
3. [#8](https://github.com/kafkade/cork/issues/8) Usage report rendering: today and week totals, top apps, pickups, empty days.
4. [#9](https://github.com/kafkade/cork/issues/9) Extension memory: peak memory of the monitor in a release build.

### Features

1. [#10](https://github.com/kafkade/cork/issues/10) Rule model and policy compiler in the core: groups, sessions, schedules, passes,
   generations, one store per rule, a precompiled state timeline, the cross-process
   lock, and crash-safe Stop all, with tests for duplicate, late, reversed, and
   missed callbacks (ADR 0006).
2. [#11](https://github.com/kafkade/cork/issues/11) Groups: create, rename, edit in Apple's picker, delete (clearing their rules).
3. [#12](https://github.com/kafkade/cork/issues/12) Focus sessions with Live Activity and early end.
4. [#13](https://github.com/kafkade/cork/issues/13) Custom shield (configuration extension) for block and pause groups.
5. [#14](https://github.com/kafkade/cork/issues/14) Schedules: weekly windows, overnight windows, overlap with sessions, the
   20-activity budget.
6. [#15](https://github.com/kafkade/cork/issues/15) Pause before opening: pause screen, intention, passes (shipped only if spike 2
   passed).
7. [#16](https://github.com/kafkade/cork/issues/16) Pomodoro cycles: work and breaks, long breaks, Live Activity, notifications.
8. [#17](https://github.com/kafkade/cork/issues/17) Session history in the core (local SQLite) and a simple history view, after
   [#22](https://github.com/kafkade/cork/issues/22) decides whether it is encrypted at rest.
9. [#18](https://github.com/kafkade/cork/issues/18) Usage report screen.
10. [#19](https://github.com/kafkade/cork/issues/19) Authorization revoked or app reinstalled: detect, explain, recover.
11. [#20](https://github.com/kafkade/cork/issues/20) Brand adoption: app icon, accent colour, display name.

### Sign-off

[#21](https://github.com/kafkade/cork/issues/21): alpha is done after a week of daily use with no stranded shields and these
recorded checks: force-quit and reboot during a session; authorization revoked and
restored; delete and reinstall; overlapping and overnight windows; a DST or
time-zone change; notifications off; the 20-activity limit reached; Stop all from
every state, including cork killed part-way through it.

## Beta: Everyday depth

[Milestone](https://github.com/kafkade/cork/milestone/2)

Daily time limits per group; strict mode; task links (Reminders, then App Intents
for brega, Things, TickTick) with one time-accounting owner; widgets and Control
Center controls; App Intents and Focus filters; history export (JSON, CSV).

## 1.0: Public release

[Milestone](https://github.com/kafkade/cork/milestone/3)

Distribution entitlement approved; TestFlight then App Store; onboarding;
accessibility audit; Spanish localisation; privacy notice; app-sites page.

## 2.0: Mac

[Milestone](https://github.com/kafkade/cork/milestone/4)

A native macOS app with its own blocking mechanism (Screen Time APIs don't work for
third-party Mac apps); research first.

## 3.0: Together

[Milestone](https://github.com/kafkade/cork/milestone/5)

Optional device-to-device sync of groups, schedules, and history, end-to-end
encrypted, never required.
