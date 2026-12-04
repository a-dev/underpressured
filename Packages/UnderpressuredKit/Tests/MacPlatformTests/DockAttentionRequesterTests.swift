@testable import MacPlatform
import Testing

@MainActor
@Suite struct DockAttentionRequesterTests {
    @Test(arguments: [true, false])
    func bouncesOnlyWhenEnabled(enabled: Bool) {
        var bounces = 0
        let requester = DockAttentionRequester(isEnabled: { enabled }, request: { bounces += 1 })
        requester.requestAttention()
        #expect(bounces == (enabled ? 1 : 0))
    }
}
