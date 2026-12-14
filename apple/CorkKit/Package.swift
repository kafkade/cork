// swift-tools-version: 6.0
import PackageDescription

// iPhone only (N-10). CorkFFI.xcframework and Sources/CorkKit/Generated come from
// scripts/build-corkkit.sh and aren't committed.
let package = Package(
    name: "CorkKit",
    platforms: [.iOS("26.5")],
    products: [.library(name: "CorkKit", targets: ["CorkKit"])],
    targets: [
        .binaryTarget(name: "CorkFFI", path: "CorkFFI.xcframework"),
        .target(
            name: "CorkKit",
            dependencies: ["CorkFFI"],
            exclude: ["Generated/CorkFFI.h", "Generated/CorkFFI.modulemap"]
        ),
        .testTarget(name: "CorkKitTests", dependencies: ["CorkKit"]),
    ]
)
