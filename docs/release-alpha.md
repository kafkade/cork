# Alpha release scope: source of truth

**Status:** Approved by the maintainer on 2026-12-27 (proposed 2026-12-13). The
requirement IDs are stable. This file restates the Alpha scope approved in
[ADR 0001](adr/0001-release-stages-and-roadmap.md), the other accepted ADRs, and the
acceptance criteria of the Alpha milestone issues; it adds no scope. Each issue lists
its requirement IDs in a Delivery section, and issues labelled `spec` go through a
Spec Kit feature.
GitHub milestone: [Alpha: Daily driver](https://github.com/kafkade/cork/milestone/1);
roadmap issue [#26](https://github.com/kafkade/cork/issues/26).

## Which document governs

| Question | Governing document |
| --- | --- |
| What is in or out of the Alpha, and how readiness is judged | **This file** |
| Why consequential decisions were made | [ADRs](adr/); stages and ordering in [ADR 0001](adr/0001-release-stages-and-roadmap.md) |
| Order, priority, and status of work | The milestone and roadmap issue #26; the [roadmap](roadmap.md) is a summary |
| Approved decisions and open questions | [`PROJECT-BRIEF.md`](../PROJECT-BRIEF.md) |
| Current product truth | [`PRODUCT.md`](../PRODUCT.md) (its privacy promise is a draft, #23) |
| Design of risky or multi-PR features | Spec Kit features in `specs/` (see `AGENTS.md`) |

Requirement IDs are stable: never renumber or reuse them. Issues, specs, PRs, and
tests reference them. Changing Alpha scope needs maintainer approval and an update
to this file, the roadmap, and the milestone.

## Target user and problem

The maintainer, on their own iPhone with development signing. They want space
between an impulse and a distracting app, without a subscription, account, or
tracking, and without ever being stuck behind a block
([`PRODUCT.md`](../PRODUCT.md), [`PROJECT-BRIEF.md`](../PROJECT-BRIEF.md)).

## Essential journeys

From [docs/concept.md](concept.md#main-flows):

| ID | Journey |
| --- | --- |
| J1 | Authorize Screen Time and create a first group. |
| J2 | Start a focus session that blocks chosen groups now, and end it early. |
| J3 | Set a recurring schedule, including an overnight window. |
| J4 | Meet a paused app's shield, take a breath, and open it for a few minutes or not. |
| J5 | Run Pomodoro cycles that block during work and lift during breaks. |
| J6 | See today's and this week's screen time on this iPhone. |
| J7 | End every block at once with **Stop all**, from any state. |

## Requirements

### Functional

| ID | Requirement | Acceptance | Source |
| --- | --- | --- | --- |
| R-01 | Screen Time authorization (J1) | Individual FamilyControls authorization. If declined: explain, offer to retry, and keep focus cycles usable without blocking. | concept (First run), ADR 0002, #4, #35 |
| R-02 | Groups (J1) | Create, rename, edit in Apple's picker, and delete groups of apps, categories, and websites; deleting clears every rule that uses the group. Each group is block or pause. Tokens are stored opaque. | #11 |
| R-03 | Rules and precedence | One store per rule; overlapping sessions and schedules combine (most restrictive wins) and ending one never lifts another; duplicate, late, reversed, or missed callbacks converge on the state valid now. | ADR 0006, #10 |
| R-04 | Focus sessions (J2) | Presets of 25, 50, and 90 minutes plus custom; shields apply at once; a Live Activity shows the time left; early end with a short confirmation. | #12 |
| R-05 | Custom shield (J2–J4) | The shield configuration extension draws block and pause styles in the brand, light and dark, with calm copy. | #13 |
| R-06 | Schedules (J3) | Weekly windows by day, start, and end, including windows that cross midnight; next start and end on the home screen; the 20-activity budget refuses a 21st rule with a clear message. | #14, ADR 0006 |
| R-07 | Pause before opening (J4) | The shield's button opens cork's pause screen: breathing, an optional one-line intention, then "Open for N minutes" or "Not now". Passes apply only to individually chosen apps and ship only if #7 proves re-shielding on device; otherwise the pause ends in "Not now" or a manual unblock. | #15, #7, ADR 0006 |
| R-08 | Pomodoro cycles (J5) | 25/5 with a long break every 4 by default; blocking during work; the Live Activity shows the phase; notifications at phase changes. Short-break handling follows #6. | #16, #6 |
| R-09 | Session history | Local history of sessions, cycles, and intentions, with a simple history view, encrypted at rest through kafkade-core; the remaining storage decisions are in #22. | #17, #22, ADR 0004 |
| R-10 | Usage report (J6) | Today and this week on this iPhone: totals, time by app and category, and pickups, labelled as Apple defines them; empty days show an empty state. | #18, #8 |
| R-11 | Stop all (J7) | Always available in the app; clears every store and stops monitoring; crash-safe and idempotent, finishing pending cleanup on the next launch or callback. | AGENTS.md, ADR 0006, #4, #10 |
| R-12 | Revoked authorization and reinstall | Detect revoked authorization on launch and foreground, explain calmly, and stop showing blocks as active; recover after re-authorization; behave correctly after delete and reinstall. | #19 |
| R-13 | Brand in the app | App icon (light, dark, tinted), accent colour, and the lowercase display name `cork`. | #20 |

### Non-functional

| ID | Requirement | Acceptance | Source |
| --- | --- | --- | --- |
| N-01 | On device only | No account, server, analytics, crash reporting, advertising, or third-party SDKs; cork transmits no user data; logs contain no tokens, intentions, or schedule contents. | AGENTS.md, ADR 0004 |
| N-02 | Usage data boundary | Usage data stays inside the DeviceActivityReport extension; nothing is written to the App Group, app storage, logs, or the core. | AGENTS.md, ADR 0004, #8 |
| N-03 | Never strand the user | Shields end on time when cork isn't running, proven on device rather than assumed. | AGENTS.md, ADR 0006, #6, #7 |
| N-04 | Calm, not punitive | No streak shaming, guilt copy, or dark patterns. | AGENTS.md |
| N-05 | Screen Time APIs only | Blocking uses only FamilyControls, ManagedSettings, and DeviceActivity; no VPN, content filter, MDM profile, or traffic inspection. | ADR 0002 |
| N-06 | Small extensions | All four extensions are Swift only and don't link the core; the monitor's peak memory in a release build on device is recorded with the snapshot size limit it implies. | ADR 0003, #9 |
| N-07 | Core boundary | `cork-core` has no platform I/O; Swift calls it off the main actor through one serial actor; Rust panics never unwind across the boundary. | ADR 0003, #2 |
| N-08 | Versioned policy snapshot | The snapshot in the App Group is versioned JSON written only by the app; its format is a compatibility boundary. | ADR 0003, ADR 0006 |
| N-09 | Background timing | Sessions and phases keep their true deadline; every callback and app foreground reconciles; the error between deadline and unshield is measured on device. | architecture (Timing), #6 |
| N-10 | Platform | iPhone only, minimum iOS 26.5, development signing; no Mac destinations on the iPhone target. | PROJECT-BRIEF, architecture, AGENTS.md, #3 |

## Foundations and spikes

These issues carry no requirement of their own; they enable or prove the ones above.

| Issue | Supports |
| --- | --- |
| #34 Relicense to AGPL-3.0-only (before any kafkade-core package ships) | R-09 |
| #2 Rust workspace, UniFFI, `CorkKit`, CI | N-07 |
| #3 XcodeGen project, extensions, App Group, bundle identifiers | N-10, R-05, R-10 |
| #4 Device proof | R-01, R-11, N-03 |
| #6 Short phases spike | N-03, N-09, R-08 |
| #7 Pause handoff spike | R-07, N-03 |
| #8 Usage report spike | R-10, N-02 |
| #9 Extension memory spike | N-06, N-08 |
| #22 Decide session history storage on kafkade-core | R-09 |

[#5](https://github.com/kafkade/cork/issues/5) (distribution entitlement request)
runs in parallel and doesn't gate the Alpha.

## Explicitly not in the Alpha

From [`PROJECT-BRIEF.md`](../PROJECT-BRIEF.md) and the [roadmap](roadmap.md):

- Daily time limits, strict mode, and task links (Beta).
- Widgets, Control Center controls, App Intents, Focus filters, and history export (Beta).
- TestFlight, the App Store, onboarding, accessibility audit, and Spanish (1.0).
- The Mac app (2.0) and sync (3.0).

## Release is ready when

The sign-off in [#21](https://github.com/kafkade/cork/issues/21) passes: a week of
daily use on the maintainer's iPhone with no stranded shields, and recorded results
for force-quit and reboot during a session; authorization revoked and restored;
delete and reinstall; overlapping and overnight windows; a DST or time-zone change;
notifications off; the 20-activity limit reached; and Stop all from every state,
including cork killed part-way through it.
