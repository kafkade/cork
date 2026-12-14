import Foundation
import Synchronization
import XCTest

@testable import CorkKit

final class CorkCoreTests: XCTestCase {
    func testVersionRoundTrip() async throws {
        let version = try await CorkCore().version()
        XCTAssertNotNil(version.wholeMatch(of: /\d+\.\d+\.\d+/), version)
    }

    @MainActor
    func testCallsRunOffTheMainActor() async throws {
        XCTAssertTrue(Thread.isMainThread)
        let ranOnMain = try await CorkCore().call { Thread.isMainThread }
        XCTAssertFalse(ranOnMain)
    }

    func testConcurrentCallsAreSerialized() async throws {
        let core = CorkCore()
        let overlap = Overlap()
        try await withThrowingTaskGroup(of: String.self) { group in
            for _ in 0..<50 {
                group.addTask {
                    try await core.call {
                        overlap.enter()
                        defer { overlap.leave() }
                        Thread.sleep(forTimeInterval: 0.001)
                        return try coreVersion()
                    }
                }
            }
            var count = 0
            for try await _ in group { count += 1 }
            XCTAssertEqual(count, 50)
        }
        XCTAssertEqual(overlap.maximum, 1)
    }
}

/// Records the most calls ever inside the core at once.
private final class Overlap: Sendable {
    private let state = Mutex((current: 0, maximum: 0))

    func enter() {
        state.withLock {
            $0.current += 1
            $0.maximum = max($0.maximum, $0.current)
        }
    }

    func leave() {
        state.withLock { $0.current -= 1 }
    }

    var maximum: Int { state.withLock { $0.maximum } }
}

final class CorkCoreErrorTests: XCTestCase {
    func testCoreErrorsArriveTyped() async {
        do {
            try await CorkCore().call { try probeError() }
            XCTFail("probeError should throw")
        } catch {
            XCTAssertEqual(error as? CorkError, .core(.InvalidInput(reason: "probe")))
        }
    }
}
