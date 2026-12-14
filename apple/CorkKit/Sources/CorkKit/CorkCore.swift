import Dispatch
import Synchronization

/// What every `CorkCore` call can throw.
public enum CorkError: Error, Equatable, Sendable {
    /// The core returned an error.
    case core(CoreError)
    /// The core panicked, in this call or earlier in this process (ADR 0007).
    case coreUnavailable
}

/// The only way app code calls the Rust core. Calls run on this actor, never on the
/// main actor, one at a time.
public actor CorkCore {
    /// Process-wide, because every instance shares the same Rust state. Once set,
    /// it stays set until the process ends.
    private static let unavailable = Mutex(false)

    public init() {}

    /// The `cork-core` version.
    public func version() throws -> String {
        try call { try coreVersion() }
    }

    /// Runs one synchronous core call. A `CoreError` becomes `CorkError.core`; any
    /// other error is a panic or a UniFFI internal failure, so the core is treated
    /// as unavailable from then on. Nothing is logged.
    func call<T: Sendable>(_ body: @Sendable () throws -> T) throws -> T {
        dispatchPrecondition(condition: .notOnQueue(.main))
        if Self.unavailable.withLock({ $0 }) {
            throw CorkError.coreUnavailable
        }
        do {
            return try body()
        } catch let error as CoreError {
            throw CorkError.core(error)
        } catch {
            Self.unavailable.withLock { $0 = true }
            throw CorkError.coreUnavailable
        }
    }
}
