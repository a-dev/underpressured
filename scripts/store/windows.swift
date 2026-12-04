// Print the on-screen windows of one process as JSON, front to back.
// Usage: swift windows.swift <pid>. Bounds are in points, origin at the top left of the main display.
import CoreGraphics
import Foundation

guard CommandLine.arguments.count == 2, let pid = Int(CommandLine.arguments[1]) else {
    FileHandle.standardError.write(Data("usage: windows <pid>\n".utf8))
    exit(2)
}
let info = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
let windows: [[String: Any]] = info.compactMap { window in
    guard (window[kCGWindowOwnerPID as String] as? Int) == pid,
          let bounds = window[kCGWindowBounds as String] as? [String: Double] else { return nil }
    return [
        "id": window[kCGWindowNumber as String] as? Int ?? 0,
        "layer": window[kCGWindowLayer as String] as? Int ?? 0,
        "name": window[kCGWindowName as String] as? String ?? "",
        "x": bounds["X"] ?? 0, "y": bounds["Y"] ?? 0,
        "w": bounds["Width"] ?? 0, "h": bounds["Height"] ?? 0,
    ]
}
let data = try JSONSerialization.data(withJSONObject: windows, options: [.sortedKeys])
print(String(decoding: data, as: UTF8.self))
