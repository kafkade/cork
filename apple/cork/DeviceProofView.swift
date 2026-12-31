#if DEBUG
import DeviceActivity
import FamilyControls
import ManagedSettings
import SwiftUI

/// Debug-only screen for the device proof (#4): individual authorization, one group
/// from Apple's picker, one shield in a named store, and Stop all. It never ships in
/// a Release build; the first-run flow (#35), groups (#11), and rules (#10) replace it.
struct DeviceProofView: View {
    @StateObject private var center = AuthorizationCenter.shared
    @State private var selection = FamilyActivitySelection()
    @State private var isPickerPresented = false
    @State private var log: [String] = []

    private let store = ManagedSettingsStore(named: .deviceProof)

    var body: some View {
        List {
            Section("Authorization") {
                LabeledContent("Status", value: center.authorizationStatus.label)
                Button("Request authorization") {
                    Task { await requestAuthorization() }
                }
            }
            Section("Group") {
                Button("Choose apps, categories, and websites") {
                    isPickerPresented = true
                }
                LabeledContent("Apps", value: "\(selection.applicationTokens.count)")
                LabeledContent("Categories", value: "\(selection.categoryTokens.count)")
                LabeledContent("Websites", value: "\(selection.webDomainTokens.count)")
            }
            Section("Shield") {
                Button("Apply shield") { applyShield() }
                Button("Clear shield") { clearShield() }
            }
            Section {
                Button("Stop all", role: .destructive) { stopAll() }
            } footer: {
                Text("Clears every store cork uses and stops all monitoring.")
            }
            Section("Log") {
                ForEach(Array(log.enumerated().reversed()), id: \.offset) { entry in
                    Text(entry.element)
                        .font(.caption.monospaced())
                }
            }
        }
        .navigationTitle("Device proof")
        .familyActivityPicker(isPresented: $isPickerPresented, selection: $selection)
        .onChange(of: selection) {
            note("Picked \(selection.applicationTokens.count) apps, \(selection.categoryTokens.count) categories, \(selection.webDomainTokens.count) websites")
        }
    }

    private func requestAuthorization() async {
        note("Requesting individual authorization")
        do {
            try await AuthorizationCenter.shared.requestAuthorization(for: .individual)
            note("Authorization: \(AuthorizationCenter.shared.authorizationStatus.label)")
        } catch {
            note("Authorization failed: \(error)")
        }
    }

    private func applyShield() {
        store.shield.applications = selection.applicationTokens.isEmpty
            ? nil : selection.applicationTokens
        store.shield.applicationCategories = selection.categoryTokens.isEmpty
            ? nil : .specific(selection.categoryTokens)
        store.shield.webDomains = selection.webDomainTokens.isEmpty
            ? nil : selection.webDomainTokens
        note("Applied shield to the picked group")
    }

    private func clearShield() {
        store.clearAllSettings()
        note("Cleared the shield")
    }

    private func stopAll() {
        // The default store and every named store cork has used, then monitoring.
        ManagedSettingsStore().clearAllSettings()
        for name in ManagedSettingsStore.Name.allCork {
            ManagedSettingsStore(named: name).clearAllSettings()
        }
        DeviceActivityCenter().stopMonitoring()
        note("Stop all: cleared every store and stopped monitoring")
    }

    private func note(_ message: String) {
        let time = Date.now.formatted(date: .omitted, time: .standard)
        log.append("\(time) \(message)")
    }
}

// Computed, because `ManagedSettingsStore.Name` isn't `Sendable` in Swift 6.
extension ManagedSettingsStore.Name {
    static var deviceProof: Self { Self("deviceProof") }
    /// Every named store cork creates; Stop all clears each one.
    static var allCork: [Self] { [.deviceProof] }
}

extension AuthorizationStatus {
    var label: String {
        switch self {
        case .notDetermined: "Not determined"
        case .denied: "Denied"
        case .approved: "Approved"
        // Newer SDKs add cases (iOS 27: approvedWithDataAccess); show them by name.
        default: String(describing: self)
        }
    }
}
#endif
