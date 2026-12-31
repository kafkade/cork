# Roadmap

Stages follow [ADR 0001](adr/0001-release-stages-and-roadmap.md) (Accepted). Each
stage is a GitHub milestone with an ordered tracking issue, and each item below is one
PR-sized issue. GitHub is the source of truth for status; this file is a summary.

The current stage's tracking issue is the **roadmap issue**, titled `Roadmap: <stage>`
(now [#26](https://github.com/kafkade/cork/issues/26)). It orders the work with a priority for each item (P0 gates the stage
or could strand a user, P1 is stage scope, P2 any time), keeps the same order in its
sub-issues, and puts any `Session handoff:` issue left by a session first. When a
stage ships, its roadmap issue closes and the next stage's tracking issue is renamed
to take its place.

Issues labelled `spec` go through a Spec Kit feature in `specs/` first. Tracking
issues labelled `release` cut a release when they're complete.

## Alpha: Daily driver

Personal daily use on the maintainer's iPhone with development signing. The order
proves the risky platform behaviour on a real device before building features on it.

[Milestone](https://github.com/kafkade/cork/milestone/1) · roadmap issue [#26](https://github.com/kafkade/cork/issues/26) · scope and requirement IDs in [release-alpha.md](release-alpha.md) (approved 2026-12-27) · release 0.1.0, development signing

### Foundations and device proof

1. [#2](https://github.com/kafkade/cork/issues/2) Rust workspace (`cork-core`), UniFFI bindings, `CorkKit`, and CI for Rust
   and an unsigned simulator build (done).
2. [#34](https://github.com/kafkade/cork/issues/34) Relicense to AGPL-3.0-only with the kafkade names policy: cork uses
   kafkade-core's shared packages, and an app must be relicensed before it ships one
   (done).
3. [#3](https://github.com/kafkade/cork/issues/3) XcodeGen project: the app, four Screen Time extensions, App Group, Family
   Controls capability, bundle identifiers decided (ADR), and the app built without
   `cork-ffi`'s test-only `probes` feature (done; [ADR 0008](adr/0008-bundle-identifiers.md)).
4. [#4](https://github.com/kafkade/cork/issues/4) Device proof: development signing on the maintainer's iPhone, individual
   authorization, one group from the picker, one shield applied and cleared, and
   **Stop all**.
5. [#5](https://github.com/kafkade/cork/issues/5) Request the Family Controls distribution entitlement for the app and each
   extension (runs in parallel; gates 1.0's TestFlight, not the alpha).

### Spikes (on device, results recorded in the issue)

1. [#6](https://github.com/kafkade/cork/issues/6) Short phases: a 25-minute session and a 5-minute break ending in the
   background via warning times and reconciliation; measure the error.
2. [#7](https://github.com/kafkade/cork/issues/7) Pause handoff: shield button writes a single-use request to the App Group,
   then `.openParentalControlsApp` opens the pause screen; a pass lifts one
   individually chosen app's shield, and the monitor restores it from a precompiled
   state when the pass expires with cork not running.
3. [#8](https://github.com/kafkade/cork/issues/8) Usage report rendering: today and week totals, top apps, pickups, empty days.
4. [#9](https://github.com/kafkade/cork/issues/9) Extension memory: peak memory of the monitor in a release build.

### Features

1. [#10](https://github.com/kafkade/cork/issues/10) Rule model and policy compiler in the core: groups, sessions, schedules,
   passes, generations, one store per rule, a precompiled state timeline, the
   cross-process lock, and crash-safe Stop all, with tests for duplicate, late,
   reversed, and missed callbacks (ADR 0006).
2. [#35](https://github.com/kafkade/cork/issues/35) First run and Screen Time authorization: explain, authorize or decline and
   retry, first group, first session or pause.
3. [#11](https://github.com/kafkade/cork/issues/11) Groups: create, rename, edit in Apple's picker, delete (clearing their rules).
4. [#12](https://github.com/kafkade/cork/issues/12) Focus sessions with Live Activity and early end.
5. [#14](https://github.com/kafkade/cork/issues/14) Schedules: weekly windows, overnight windows, overlap with sessions, the
   20-activity budget.
6. [#19](https://github.com/kafkade/cork/issues/19) Authorization revoked or app reinstalled: detect, explain, recover (before
   polish, because it could strand a user).
7. [#13](https://github.com/kafkade/cork/issues/13) Custom shield (configuration extension) for block and pause groups.
8. [#15](https://github.com/kafkade/cork/issues/15) Pause before opening: pause screen, intention, passes (shipped only if
   spike 2 passed).
9. [#16](https://github.com/kafkade/cork/issues/16) Pomodoro cycles: work and breaks, long breaks, Live Activity, notifications.
10. [#22](https://github.com/kafkade/cork/issues/22) Decide session history storage on kafkade-core: key policy, timing against
    kafkade-core's phases, backups, and where the storage code lives (after
    kafkade/kafkade-core#29 adds cork to kafkade-core's roadmap).
11. [#17](https://github.com/kafkade/cork/issues/17) Session history, encrypted through kafkade-core's `kafkade-store`, and a
    simple history view.
12. [#18](https://github.com/kafkade/cork/issues/18) Usage report screen.
13. [#20](https://github.com/kafkade/cork/issues/20) Brand adoption: app icon, accent colour, display name.

Also in the milestone: [#30](https://github.com/kafkade/cork/issues/30), skipping the slow CI jobs on documentation-only
changes.

### Sign-off

[#21](https://github.com/kafkade/cork/issues/21): alpha is done after a week of daily use with no stranded shields and these
recorded checks: force-quit and reboot during a session; authorization revoked and
restored; delete and reinstall; overlapping and overnight windows; a DST or
time-zone change; notifications off; the 20-activity limit reached; Stop all from
every state, including cork killed part-way through it.

## Beta: Everyday depth

[Milestone](https://github.com/kafkade/cork/milestone/2) · tracking issue [#52](https://github.com/kafkade/cork/issues/52) · release 0.2.0, development signing

Blocking depth first, with strict mode proven against the alpha's sign-off matrix;
the brega handoff before any task link
([ADR 0005](adr/0005-task-integrations.md)); surfaces after the actions they expose;
export once history's format is stable.

1. [#37](https://github.com/kafkade/cork/issues/37) Daily time limits per group.
2. [#38](https://github.com/kafkade/cork/issues/38) Strict mode: no early end, a delayed unlock, and no way to strand anyone.
3. [#36](https://github.com/kafkade/cork/issues/36) One owner for credited time with brega (shared session ID).
4. [#39](https://github.com/kafkade/cork/issues/39) Link sessions to Apple Reminders.
5. [#40](https://github.com/kafkade/cork/issues/40) "Start focus for task" App Intent for brega, Things, and TickTick.
6. [#41](https://github.com/kafkade/cork/issues/41) Shortcuts actions and Focus filters.
7. [#42](https://github.com/kafkade/cork/issues/42) Widgets and Control Center controls.
8. [#43](https://github.com/kafkade/cork/issues/43) Export history as JSON and CSV.

## 1.0: Public release

[Milestone](https://github.com/kafkade/cork/milestone/3) · tracking issue [#53](https://github.com/kafkade/cork/issues/53) · release 1.0.0 on the App Store

1. [#5](https://github.com/kafkade/cork/issues/5) Distribution entitlement approved (requested during the alpha).
2. [#44](https://github.com/kafkade/cork/issues/44) Reserve the App Store name and check trademarks.
3. [#23](https://github.com/kafkade/cork/issues/23) Approve the privacy promise, after [#22](https://github.com/kafkade/cork/issues/22) settles backups.
4. [#45](https://github.com/kafkade/cork/issues/45) Privacy notice and App Store privacy details.
5. [#46](https://github.com/kafkade/cork/issues/46) Onboarding for a public release.
6. [#47](https://github.com/kafkade/cork/issues/47) Accessibility audit.
7. [#48](https://github.com/kafkade/cork/issues/48) Spanish localisation.
8. [#25](https://github.com/kafkade/cork/issues/25) Brand rollout and the website in kafkade/app-sites.
9. [#49](https://github.com/kafkade/cork/issues/49) TestFlight beta.
10. [#50](https://github.com/kafkade/cork/issues/50) App Store submission.

## 2.0: Mac

[Milestone](https://github.com/kafkade/cork/milestone/4) · tracking issue [#54](https://github.com/kafkade/cork/issues/54) · release 2.0.0

A native macOS app with its own blocking mechanism (Screen Time APIs don't work for
third-party Mac apps). Research first in [#24](https://github.com/kafkade/cork/issues/24); the Mac app's issues are filed from
its ADR.

## 3.0: Together

[Milestone](https://github.com/kafkade/cork/milestone/5) · tracking issue [#55](https://github.com/kafkade/cork/issues/55) · release 3.0.0

[#51](https://github.com/kafkade/cork/issues/51): optional device-to-device sync of groups, schedules, and history, end-to-end
encrypted, never required, through kafkade-core's `kafkade-sync`.
