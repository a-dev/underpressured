import Foundation

/// Presentation preferences stored as plain `UserDefaults` keys. They change no image-processing rule,
/// so they stay out of `AppSettings`. A missing or non-Bool value reads as the default.
public enum AppPreferences: String, CaseIterable, Sendable {
    case showsRowPreviews
    case bouncesDockOnFinish
    case notifiesOnlyInBackground

    public var key: String { rawValue }

    public var defaultValue: Bool {
        switch self {
        case .showsRowPreviews: true
        case .bouncesDockOnFinish: false
        case .notifiesOnlyInBackground: true
        }
    }

    public func value(in defaults: UserDefaults = .standard) -> Bool {
        defaults.object(forKey: key) as? Bool ?? defaultValue
    }
}
