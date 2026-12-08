# cork concept

Status: concept, 2026-12-07. Decisions are in [PROJECT-BRIEF.md](../PROJECT-BRIEF.md);
this document describes the product they add up to.

## The problem

Phones are designed to be picked up. Apple's Screen Time limits are easy to dismiss
and feel like parental controls. The good alternatives (Opal, Jomo, one sec) work,
but they are subscriptions with accounts and analytics, and most treat focus as a
streak to defend. There is room for a calm, private, free, and open app that does
the same jobs well.

## Principles

1. **Space, not walls.** The core move is a pause between impulse and app. Hard
   blocks exist for focus time, but the default tone is "are you sure?", not "no".
2. **On-device only.** No account, no server, no analytics. Apple gives the cork app
   only opaque tokens for the apps you choose; we keep it that way.
3. **Never strand the user.** One **Stop all** control ends every block. Blocks are
   designed to end on time even when cork isn't running; that, and what happens when
   cork is removed, are verified on device before alpha sign-off.
4. **Calm.** No streak shaming, no guilt copy, no confetti for not using your phone.
5. **Focus is the point, blocking is the means.** Sessions can be tied to the work
   they protect (later: tasks from brega, Reminders, Things, TickTick).

## Vocabulary

| Term | Meaning |
| --- | --- |
| Group | A named set of apps, app categories, and websites, chosen in Apple's picker ("Social", "News", "Games") |
| Session | Blocking one or more groups now, for a duration |
| Schedule | Blocking groups during recurring weekly windows ("weekdays 9–12") |
| Pause | A breath and an intention before a chosen app opens, then a short pass |
| Pass | A temporary allowance for one app after a pause (for example 5 minutes) |
| Focus cycle | Pomodoro: work blocks (with a session) and breaks (without) |
| Shield | Apple's full-screen cover shown instead of a blocked app |

## Feature map

| Feature | Alpha | Beta | 1.0 | Later |
| --- | :---: | :---: | :---: | :---: |
| Groups (apps, categories, websites) | ✓ | | | |
| Focus sessions with Live Activity | ✓ | | | |
| Schedules, including overnight | ✓ | | | |
| Pause before opening, with passes | ✓ | | | |
| Pomodoro cycles that block during work | ✓ | | | |
| Usage report (today and week) | ✓ | | | |
| Stop all | ✓ | | | |
| Custom shield in the brand style | ✓ | | | |
| Daily time limits per group | | ✓ | | |
| Strict mode (no early end, delayed unlock) | | ✓ | | |
| Task links (Reminders; App Intents for brega, Things, TickTick via Shortcuts) | | ✓ | | |
| Widgets, Control Center controls, App Intents, Focus filters | | ✓ | | |
| Export history (JSON, CSV) | | ✓ | | |
| Onboarding, accessibility, Spanish localisation | | | ✓ | |
| TestFlight and App Store (entitlement approved) | | | ✓ | |
| macOS app with its own blocking mechanism | | | | 2.0 |
| Device-to-device sync | | | | 3.0 |

## Main flows

### First run

1. One screen saying what cork does and what Apple will ask.
2. Screen Time authorization (individual). If declined: explain, offer to retry,
   and keep the app usable for focus cycles without blocking.
3. Create the first group in Apple's picker, prefilled names suggested.
4. Offer the two most useful starts: "Focus for 25 minutes" and "Add a pause to
   Instagram-like apps" (the user picks the apps; we never know which).

### Focus session

Pick group(s) and a duration (presets 25, 50, 90 minutes; custom). Shields apply at
once. A Live Activity shows the time left. Ending early is one tap with a short
confirmation; **Stop all** is always in the app.

### Schedule

Pick groups, days, and a start and end time; windows may cross midnight. Schedules
show their next start and end on the home screen. Overlapping schedules and sessions
combine (the most restrictive wins); ending one never lifts another's block
([ADR 0006](adr/0006-rule-precedence.md)).

### Pause before opening

Groups can be set to **pause** instead of **block**. Opening a paused app shows the
shield with a calm message and "Take a breath". That opens cork's pause screen: a
few seconds of breathing, an optional one-line intention ("check the event time"),
then "Open for 5 minutes" or "Not now". A pass lifts that app's shield for the chosen
minutes, then it returns. Pause works for apps chosen individually. An app covered
only through its category is block-only, with the ordinary shield, because Apple
identifies it to cork only by category; the group editor says so. In alpha, passes
ship only once re-shielding is proven on device; until then the pause ends in "Not
now" or a manual unblock.

### Pomodoro

A focus cycle alternates work (blocking chosen groups) and breaks (no blocking):
25/5 with a long break every 4 by default. The Live Activity shows the phase.
Short breaks are under Apple's 15-minute interval minimum, so phase changes are
reconciled from saved deadlines whenever the app or an extension runs, and the
alpha may ask the user to tap to start a break (see the limits below).

### Usage report

Today and this week on this iPhone: total screen time, time by app and category,
and pickups, drawn by Apple's report extension. Labels follow Apple's definitions
exactly; we don't claim parity with Settings. Empty days show an empty state, not an
error.

## Platform mechanics and limits

cork is built on Apple's Screen Time APIs. Each limit below shapes the design.

| Fact | Consequence |
| --- | --- |
| Blocking needs FamilyControls authorization (individual); the user can revoke it in Settings and can delete the app | Detect revocation on launch, explain, and stop showing active blocks as active |
| Shields live in ManagedSettingsStore; stores combine and the most restrictive setting wins | One store per rule; passes are recompiled into rule stores, not a separate store |
| DeviceActivity intervals are at least 15 minutes; end callbacks run when the device is in use, not at an exact time | Saved deadlines plus reconciliation on every callback and app foreground; warning times at the true boundary |
| At most 20 monitored activities | Schedules and sessions share a budget; the app refuses a 21st with a clear message |
| Extensions have tight memory limits (a monitor high-water mark around 6 MB is reported) | Extensions are small Swift, no Rust; measure peak memory on device |
| ShieldAction can respond with `.openParentalControlsApp` (iOS 26.5+) to open cork, not the blocked app, and the response carries no data | The shield action leaves a single-use pause request in the App Group first; the user reopens the blocked app after a pass |
| A category shield's action identifies only the category | Passes need an individually chosen app; category-only shields are block-only |
| Extensions can't run the Rust core, and the app may not be running | The app precompiles a timeline of store states; on any callback the monitor applies the one valid now |
| Shortcuts "app is opened" automations run after the app opens and must be set up by the user | Optional extra path, documented, never required |
| Usage data is visible only inside the DeviceActivityReport extension | The report renders there; nothing is copied out |
| TestFlight and App Store need Apple's Family Controls distribution approval for the app and each extension | Alpha runs on development signing; request approval once bundle IDs are stable; forks need their own |
| These APIs fail for third-party apps on the Mac | The Mac app (2.0) needs a different mechanism, researched separately |

## Integrations (Beta)

- **Apple Reminders** through EventKit, on device.
- **brega, Things, TickTick** through App Intents: "Start focus for task" takes a task
  title and an optional link back, so their Shortcuts actions or URL schemes can
  start a session. No network APIs and no accounts.
- **Time accounting:** brega already records focus time against tasks. Before task
  links ship, exactly one app writes credited time, with a shared session ID so
  completion is recorded once ([ADR 0005](adr/0005-task-integrations.md)).

## What cork is not

Not parental controls, not a VPN or content filter, not a social accountability
app, and not a habit tracker with streaks.

## Risks

| Risk | Mitigation |
| --- | --- |
| Apple declines or delays the distribution entitlement | Alpha doesn't need it; request early with a clear self-control use case |
| Short timings feel unreliable | Spike on device first; be honest in the UI about approximate background timing |
| Passes fail to re-shield while the app isn't running | Gate passes on an on-device test; fall back to "Not now" only |
| Stranded shields after a crash or revocation | Stop all, generation checks, and a sign-off test matrix |
| Overlap with brega's focus timer | Separate roles now; one time-accounting owner before links |
| Crowded market of near-identical names | Three-model naming round with availability checks ([naming.md](naming.md)) |
