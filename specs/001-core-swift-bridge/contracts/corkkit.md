# Contract: `CorkKit` Swift API

`apple/CorkKit` is a Swift package (tools version 6.0, Swift 6 language mode) with
one library product, `CorkKit`, for iOS 26.5 and later only. It contains the
generated bindings and the `CorkCore` actor. App code calls the core only through
`CorkCore`, never through the generated functions directly.

## Public API

```swift
public enum CorkError: Error, Equatable {
    case core(CoreError)
    case coreUnavailable
}

public actor CorkCore {
    public init()
    public func version() throws -> String   // CorkError on failure
}
```

Callers outside the actor use `try await core.version()`.

## Behaviour

- Calls run on `CorkCore`, never on the main actor; concurrent calls run one at a
  time in arrival order.
- A core error becomes `CorkError.core(_)`.
- A panic (`UniffiInternalError.rustPanic`) becomes `CorkError.coreUnavailable`,
  and every later call on any `CorkCore` instance in the process throws it without
  calling the core ([data model](../data-model.md#corkcore-state-swift-actor)). The
  flag is process-wide because the Rust state behind every instance is shared.
- Nothing is logged.

## Internal call path (for tests)

`CorkCore` routes every call through one internal method that applies the rules
above. Tests reach it with `@testable import CorkKit` to drive the `probes` exports
([core FFI contract](core-ffi.md#exported-only-with-the-probes-feature)).
