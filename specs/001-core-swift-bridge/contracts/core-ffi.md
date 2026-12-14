# Contract: `cork-ffi` exports

The UniFFI surface `cork-ffi` exports from `cork-core` (D1). Every export returns
`Result<_, CoreError>` so a panic reaches Swift as a thrown error
([research R1](../research.md#r1-how-uniffi-reports-a-rust-panic-to-swift)).
Signatures are Rust; the generated Swift names are lower camel case.

## Always exported

| Rust | Generated Swift | Behaviour |
| --- | --- | --- |
| `fn core_version() -> Result<String, CoreError>` | `func coreVersion() throws -> String` | Returns `cork-core`'s version; never fails today. |

## Exported only with the `probes` feature

For `CorkKit` tests ([research R6](../research.md#r6-testing-the-error-and-panic-paths-without-shipping-them)).
The app build (#3) doesn't enable `probes`.

| Rust | Generated Swift | Behaviour |
| --- | --- | --- |
| `fn probe_error() -> Result<(), CoreError>` | `func probeError() throws` | Always returns `CoreError::InvalidInput { reason: "probe" }`. |
| `fn probe_panic() -> Result<(), CoreError>` | `func probePanic() throws` | Always panics. |

## Bindings configuration

`crates/cork-ffi/uniffi.toml`: Swift module `CorkKit`, FFI module `CorkFFI`,
module map generated. The generated Swift compiles into the `CorkKit` target.

## Rules for later features

- New exports return `Result<_, CoreError>`.
- No exported objects until a feature re-checks how their generated lifecycle calls
  behave on a panic (research R1, residual risk).
- `cork-core` doesn't depend on `uniffi`; only `cork-ffi` does.
