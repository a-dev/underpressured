import UnderpressuredApplication
import Foundation
import Testing
@testable import AppModel
import UnderpressuredCore

/// Counts attention requests instead of bouncing the Dock.
@MainActor
final class RecordingAttentionRequester: AttentionRequester {
    private(set) var requests = 0
    func requestAttention() { requests += 1 }
}

@MainActor
@Suite struct AttentionTests {
    private func makeModel(attention: RecordingAttentionRequester, notifier: any Notifier, isFrontmost: Bool) -> AppModel {
        let outcome = Outcome.optimized(Savings(originalBytes: 1_000, newBytes: 400), notes: [], output: URL(filePath: "/out"))
        let queue = Queue(parallelism: 2, pixelBudget: 1_000_000) { _, _, _, _ in outcome }
        return AppModel(
            queue: queue,
            intake: { urls, _, _ in
                ScanResult(items: urls.map { Item(source: $0, droppedRoot: nil) }, ignoredCount: 0)
            },
            notifier: notifier,
            attention: attention,
            isFrontmost: { isFrontmost })
    }

    @Test func requestsAttentionOnceWhenTheRunEnds() async {
        let attention = RecordingAttentionRequester()
        let model = makeModel(attention: attention, notifier: RecordingNotifier(), isFrontmost: false)
        #expect(attention.requests == 0)
        await model.open([URL(filePath: "/tmp/a.jpg"), URL(filePath: "/tmp/b.png")])
        await model.untilIdle()

        #expect(attention.requests == 1)
    }

    @Test func requestsAttentionWithSilentNotifierWhileFrontmost() async {
        let attention = RecordingAttentionRequester()
        let model = makeModel(attention: attention, notifier: SilentNotifier(), isFrontmost: true)
        await model.open([URL(filePath: "/tmp/a.jpg")])
        await model.untilIdle()

        #expect(attention.requests == 1)
    }

    @Test func requestsAttentionEvenWhenNoNotificationIsPosted() async {
        let attention = RecordingAttentionRequester()
        let notifier = RecordingNotifier()
        let model = makeModel(attention: attention, notifier: notifier, isFrontmost: true)
        await model.open([URL(filePath: "/tmp/a.jpg")])
        await model.untilIdle()

        #expect(notifier.posts.isEmpty)
        #expect(attention.requests == 1)
    }
}
