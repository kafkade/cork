# ADR 0003: Rust core boundary

Status: Accepted. Date: 2026-12-07.

## Context

The maintainer chose a Rust core with SwiftUI through UniFFI, as in rook and brega.
Most of cork's work is Apple frameworks, and Screen Time extensions run under
tight memory limits (developers report a device activity monitor high-water mark
around 6 MB). The core must earn its place with logic that is easy to get wrong and
worth testing in isolation.

## Decision

- **In Rust:** session and Pomodoro state machines; schedule evaluation (overnight
  windows, DST, time zones); rule precedence and policy compilation into per-rule
  store contents with generations; pass expiry; session history and migrations;
  export formats.
- **In Swift only:** every Apple framework call, and all four extensions.
- The app writes a small versioned **policy snapshot** (JSON) to the App Group for
  the extensions; the core produces it, Swift writes it.
- Swift calls the synchronous Rust API off the main actor through one serial actor.
  Rust panics never unwind across the boundary.

## Consequences

Extensions stay small and don't link the Rust library; this is a measured choice,
checked by recording the monitor's peak memory in a release build on device.
The snapshot format is a compatibility boundary and is versioned.
