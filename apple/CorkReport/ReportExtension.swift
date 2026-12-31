import DeviceActivity
import ExtensionKit
import SwiftUI

/// Shows nothing until the usage report lands (#18). Usage data never leaves this
/// extension (N-02).
@main
struct ReportExtension: DeviceActivityReportExtension {
    var body: some DeviceActivityReportScene {
        EmptyReport { _ in EmptyView() }
    }
}

// `nonisolated` keeps the conformance off the main actor, which Swift 6 requires
// for `makeConfiguration` (research R4).
nonisolated struct EmptyReport: DeviceActivityReportScene {
    let context = DeviceActivityReport.Context("empty")
    let content: (Bool) -> EmptyView

    func makeConfiguration(
        representing data: DeviceActivityResults<DeviceActivityData>
    ) async -> Bool {
        true
    }
}
