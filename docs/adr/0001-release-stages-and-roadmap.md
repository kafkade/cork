# ADR 0001: Release stages and roadmap ordering

Status: Proposed. Date: 2026-12-07.

## Context

cork depends on Apple behaviour that can only be proven on a device: Screen
Time authorization, shields that clear when the app isn't running, approximate
background timing, and the shield-to-app handoff. The roadmap needs stages so that
later ambitions (limits, strict mode, task links, Mac, sync) don't leak into the
first testable build.

## Decision

Track the roadmap as GitHub milestones, each with an ordered tracking issue:

1. **Alpha: Daily driver.** The maintainer's iPhone, development signing. Groups,
   focus sessions, schedules, pause before opening, Pomodoro, usage report, Stop
   all. Device proof and spikes come before features; a one-week sign-off matrix is
   the exit criterion.
2. **Beta: Everyday depth.** Daily limits, strict mode, task links, widgets and
   controls, App Intents, export.
3. **1.0: Public release.** Distribution entitlement, TestFlight and App Store,
   onboarding, accessibility, Spanish localisation.
4. **2.0: Mac.** A native Mac app with its own blocking mechanism.
5. **3.0: Together.** Optional end-to-end encrypted sync.

Ordering rules within a milestone: prove platform behaviour on device before
building on it; the policy model before features that apply it; anything that could
strand a user (revocation, reinstall, Stop all) before polish.

## Consequences

The alpha ships fewer features than competitors but is trustworthy. A failed spike
changes the alpha scope (for example, passes) rather than delaying it.
