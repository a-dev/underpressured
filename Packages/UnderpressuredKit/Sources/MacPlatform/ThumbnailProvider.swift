import AppKit
import QuickLookThumbnailing

/// Makes small Quick Look thumbnails of completed outputs for the file list.
/// QuickLook renders out of process, so this work stays off the processing queue and outside the pixel budget.
@MainActor
public final class ThumbnailProvider {
    public static let shared = ThumbnailProvider()

    public typealias Generate = @MainActor (URL, CGSize, CGFloat) async -> NSImage?

    private let cache = NSCache<NSString, NSImage>()
    private let generate: Generate
    private let size: CGSize
    private let scale: @MainActor () -> CGFloat

    public convenience init() {
        self.init(generate: ThumbnailProvider.quickLook,
                  scale: { NSScreen.main?.backingScaleFactor ?? 2 })
    }

    init(size: CGSize = CGSize(width: 44, height: 44),
         generate: @escaping Generate,
         scale: @escaping @MainActor () -> CGFloat = { 2 }) {
        self.size = size
        self.generate = generate
        self.scale = scale
        cache.countLimit = 500
    }

    /// The thumbnail of the file at `url`, or nil when the file is missing or QuickLook fails.
    public func thumbnail(for url: URL) async -> NSImage? {
        guard let key = Self.cacheKey(for: url) else { return nil }
        if let cached = cache.object(forKey: key as NSString) { return cached }
        guard let image = await generate(url, size, scale()) else { return nil }
        cache.setObject(image, forKey: key as NSString)
        return image
    }

    /// The output path plus its modification date, so a rewrite at the same path (Replace originals)
    /// gets a new thumbnail. Nil when the file cannot be read.
    nonisolated static func cacheKey(for url: URL) -> String? {
        // FileManager reads fresh attributes; URL resource values can be cached on the URL instance.
        guard let attributes = try? FileManager.default.attributesOfItem(atPath: url.path),
              attributes[.type] as? FileAttributeType == .typeRegular,
              let date = attributes[.modificationDate] as? Date else { return nil }
        return "\(url.standardizedFileURL.path)|\(date.timeIntervalSinceReferenceDate)"
    }

    private static func quickLook(url: URL, size: CGSize, scale: CGFloat) async -> NSImage? {
        let request = QLThumbnailGenerator.Request(fileAt: url, size: size, scale: scale,
                                                   representationTypes: .thumbnail)
        guard let representation = try? await QLThumbnailGenerator.shared.generateBestRepresentation(for: request)
        else { return nil }
        return representation.nsImage
    }
}
