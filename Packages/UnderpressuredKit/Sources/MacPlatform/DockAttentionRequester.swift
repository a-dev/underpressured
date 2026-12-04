import AppKit
import UnderpressuredApplication

/// Bounces the Dock icon once when the user turned it on. macOS bounces only while the app is inactive.
@MainActor
public final class DockAttentionRequester: AttentionRequester {
    private let isEnabled: @MainActor () -> Bool
    private let request: @MainActor () -> Void

    public convenience init() {
        self.init(isEnabled: { AppPreferences.bouncesDockOnFinish.value() },
                  request: { _ = NSApp.requestUserAttention(.informationalRequest) })
    }

    init(isEnabled: @escaping @MainActor () -> Bool, request: @escaping @MainActor () -> Void) {
        self.isEnabled = isEnabled
        self.request = request
    }

    public func requestAttention() {
        if isEnabled() { request() }
    }
}
