# ADR 0007: Errors and panics at the core boundary

Status: Accepted. Date: 2026-12-14.

## Context

[ADR 0003](0003-rust-core-boundary.md) requires that Rust panics never unwind across
the boundary. UniFFI catches every panic, but its generated Swift reports a panic as
a thrown error only for exports that can return an error; infallible exports are
called with `try!`, so a panic there crashes the app. cork must keep **Stop all**
reachable, so a core failure must not end the app.

## Decision

- Every function `cork-ffi` exports returns `Result<_, CoreError>`, even when it
  can't fail today. No exported objects until their generated lifecycle calls are
  shown to handle a panic the same way.
- `CorkKit` turns a panic into `CorkError.coreUnavailable`. After the first panic,
  every core call in the process throws it without calling the core; the core is
  not trusted again until the app restarts.
- Release builds keep Rust's default `panic = "unwind"`, which the catch depends on.
- Error values and panic messages never carry user data and are not logged.

## Consequences

- The Swift API is uniformly `throws`, including for calls that can't fail yet.
- After a panic the app keeps running and must still offer **Stop all**; features
  that need the core (#10) design that path in their specs.
- A test-only `probes` feature exports calls that fail and panic on purpose; app
  builds don't enable it.
