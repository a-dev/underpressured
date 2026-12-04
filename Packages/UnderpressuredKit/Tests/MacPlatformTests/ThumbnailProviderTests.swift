import AppKit
import Foundation
import Testing
@testable import MacPlatform

@MainActor
struct ThumbnailProviderTests {
    private func temporaryFile() throws -> URL {
        let url = FileManager.default.temporaryDirectory
            .appendingPathComponent("thumb-\(UUID().uuidString).png")
        try Data([0]).write(to: url)
        return url
    }

    @Test func missingFile_returnsNilWithoutGenerating() async {
        var calls = 0
        let provider = ThumbnailProvider(generate: { _, _, _ in calls += 1; return NSImage() })
        let missing = URL(fileURLWithPath: "/nonexistent/\(UUID().uuidString).png")
        #expect(await provider.thumbnail(for: missing) == nil)
        #expect(calls == 0)
    }

    @Test func failedGeneration_returnsNilAndIsNotCached() async throws {
        let url = try temporaryFile()
        defer { try? FileManager.default.removeItem(at: url) }
        var calls = 0
        let provider = ThumbnailProvider(generate: { _, _, _ in calls += 1; return nil })
        #expect(await provider.thumbnail(for: url) == nil)
        #expect(await provider.thumbnail(for: url) == nil)
        #expect(calls == 2)
    }

    @Test func sameFile_isCached_andRequestsThe44PointSize() async throws {
        let url = try temporaryFile()
        defer { try? FileManager.default.removeItem(at: url) }
        var calls = 0
        var sizes: [CGSize] = []
        let provider = ThumbnailProvider(generate: { _, size, _ in calls += 1; sizes.append(size); return NSImage() })
        _ = await provider.thumbnail(for: url)
        _ = await provider.thumbnail(for: url)
        #expect(calls == 1)
        #expect(sizes == [CGSize(width: 44, height: 44)])
    }

    @Test func rewrittenFile_changesCacheKey() throws {
        let url = try temporaryFile()
        defer { try? FileManager.default.removeItem(at: url) }
        try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: 1_000)], ofItemAtPath: url.path)
        let before = ThumbnailProvider.cacheKey(for: url)
        try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: 2_000)], ofItemAtPath: url.path)
        let after = ThumbnailProvider.cacheKey(for: url)
        #expect(before != nil)
        #expect(after != nil)
        #expect(before != after)
    }
}
