import CorkKit
import SwiftUI

@main
struct CorkApp: App {
    var body: some Scene {
        WindowGroup {
            #if DEBUG
            NavigationStack {
                PlaceholderView()
                    .toolbar {
                        NavigationLink("Device proof") { DeviceProofView() }
                    }
            }
            #else
            PlaceholderView()
            #endif
        }
    }
}

/// A placeholder until the first features land: the name, and the core's version
/// read once through `CorkKit` to show that the app links the core.
struct PlaceholderView: View {
    private enum CoreState {
        case loading
        case ready(String)
        case unavailable
    }

    @State private var core = CoreState.loading

    var body: some View {
        VStack(spacing: 8) {
            Text("cork")
                .font(.largeTitle)
            switch core {
            case .loading:
                EmptyView()
            case .ready(let version):
                Text(version)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            case .unavailable:
                Text("Something isn't working right now. Restarting cork may help.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }
        }
        .padding()
        .task {
            do {
                core = .ready(try await CorkCore().version())
            } catch {
                core = .unavailable
            }
        }
    }
}
