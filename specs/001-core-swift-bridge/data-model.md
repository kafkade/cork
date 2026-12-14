# Data model: Rust core and Swift bridge

Nothing in this feature is persisted. These are the types that cross the boundary
and the one piece of runtime state `CorkKit` keeps. The exact signatures are in
[contracts/](contracts/).

## CoreError (Rust, exported)

The single error type every `cork-ffi` export returns
([research R1](research.md#r1-how-uniffi-reports-a-rust-panic-to-swift)).

| Variant | Meaning | Fields |
| --- | --- | --- |
| `InvalidInput` | The caller passed a value the core rejects. | `reason`: a fixed, developer-facing string |

Rules:

- `reason` never contains user data (tokens, intentions, schedule contents); later
  variants follow the same rule (N-01, ADR 0004).
- New variants may be added by later features. Swift code switches on it with a
  default case, so adding one isn't a breaking change for callers.

## CorkError (Swift, `CorkKit`)

What every `CorkKit` call can throw.

| Case | When |
| --- | --- |
| `core(CoreError)` | The core returned an error. |
| `coreUnavailable` | The core panicked during this call or earlier in this process. |

The panic message isn't exposed or logged: it could carry data in later features.

## CorkCore state (Swift actor)

```text
ready ──(any call panics)──▶ unavailable   (until the process ends)
```

| State | A call… |
| --- | --- |
| `ready` | runs on the actor, off the main actor, and returns or throws `core(_)`; a panic moves to `unavailable` and throws `coreUnavailable` |
| `unavailable` | throws `coreUnavailable` without calling the core |

There is no transition back: after a panic no core state is trusted (spec, edge
cases; D2).

## Core version

`core_version()` returns the `cork-core` crate version (`CARGO_PKG_VERSION`). It's
the trivial round-trip value for FR-002 and SC-002.
