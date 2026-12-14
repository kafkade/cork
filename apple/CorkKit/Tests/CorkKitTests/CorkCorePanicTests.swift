import XCTest

@testable import CorkKit

/// A panic disables the core for the whole process (ADR 0007), so
/// scripts/test-corkkit.sh runs these tests last, in their own pass.
final class CorkCorePanicTests: XCTestCase {
    func testPanicMakesTheCoreUnavailable() async {
        do {
            try await CorkCore().call { try probePanic() }
            XCTFail("probePanic should throw")
        } catch {
            XCTAssertEqual(error as? CorkError, .coreUnavailable)
        }

        do {
            _ = try await CorkCore().version()
            XCTFail("the core should stay unavailable after a panic")
        } catch {
            XCTAssertEqual(error as? CorkError, .coreUnavailable)
        }
    }
}
