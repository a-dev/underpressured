@testable import MacPlatform
import Foundation
import Testing

@Suite struct AppPreferencesTests {
    private func makeDefaults() -> UserDefaults {
        let name = "AppPreferencesTests.\(UUID().uuidString)"
        let defaults = UserDefaults(suiteName: name)!
        defaults.removePersistentDomain(forName: name)
        return defaults
    }

    @Test func missingValuesReadAsDefaults() {
        let defaults = makeDefaults()
        #expect(AppPreferences.showsRowPreviews.value(in: defaults) == true)
        #expect(AppPreferences.bouncesDockOnFinish.value(in: defaults) == false)
        #expect(AppPreferences.notifiesOnlyInBackground.value(in: defaults) == true)
    }

    @Test func nonBoolValuesFallBackToDefaults() {
        let defaults = makeDefaults()
        for preference in AppPreferences.allCases {
            defaults.set("yes", forKey: preference.key)
            #expect(preference.value(in: defaults) == preference.defaultValue)
            defaults.set([1, 2], forKey: preference.key)
            #expect(preference.value(in: defaults) == preference.defaultValue)
        }
    }

    @Test func storedBoolsWin() {
        let defaults = makeDefaults()
        for preference in AppPreferences.allCases {
            defaults.set(!preference.defaultValue, forKey: preference.key)
            #expect(preference.value(in: defaults) == !preference.defaultValue)
        }
    }

    @Test func keysAreStable() {
        #expect(AppPreferences.allCases.map(\.key) == ["showsRowPreviews", "bouncesDockOnFinish", "notifiesOnlyInBackground"])
    }
}
