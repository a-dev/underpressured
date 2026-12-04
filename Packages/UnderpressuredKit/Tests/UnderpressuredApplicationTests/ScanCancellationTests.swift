import Foundation
import Synchronization
import Testing

@testable import UnderpressuredApplication
import UnderpressuredCore

/// The scan runs on a Dispatch thread, where `Task.isCancelled` is always false.
/// Cancel must still reach it, or a large folder is walked to the end after Cancel.
@MainActor
@Suite(.timeLimit(.minutes(1)))
struct ScanCancellationTests {
    private let capture = ProcessingSession.Capture(
        preset: Preset(name: "Web", quality: 80, lossless: false, resizeRule: .none, keepMetadata: false),
        outputFormat: .jpeg, destination: .exportFolder(URL(filePath: "/export")))

    private func session(_ intake: @escaping Intake) -> ProcessingSession {
        ProcessingSession(queue: Queue(parallelism: 1) { _, _, _, _ in .cancelled }, intake: intake)
    }

    @Test func intakeSeesCancelWhileScanning() async {
        let started = AsyncStream<Void>.makeStream()
        let release = DispatchSemaphore(value: 0)
        let observed = Mutex<(before: Bool, after: Bool)?>(nil)
        let session = session { _, _, isCancelled in
            let before = isCancelled()
            started.continuation.yield()
            _ = release.wait(timeout: .now() + 5)
            observed.withLock { $0 = (before, isCancelled()) }
            return ScanResult()
        }
        let capture = capture
        let open = Task { await session.open([URL(filePath: "/folder")]) { capture } }
        var iterator = started.stream.makeAsyncIterator()
        _ = await iterator.next()

        await session.cancel()
        release.signal()
        await open.value

        #expect(observed.withLock { $0?.before } == false)
        #expect(observed.withLock { $0?.after } == true)
    }

    @Test func scannerStopsWalkingAfterCancel() async {
        let gate = DispatchSemaphore(value: 0)
        let started = AsyncStream<Void>.makeStream()
        let files = WideFolder(children: 500) {
            started.continuation.yield()
            _ = gate.wait(timeout: .now() + 5)
        }
        let scanner = Scanner(files: files)
        let session = session { urls, export, isCancelled in
            scanner.scan(urls, exportFolder: export, isCancelled: isCancelled)
        }
        let capture = capture
        let open = Task { await session.open([URL(filePath: "/root", directoryHint: .isDirectory)]) { capture } }
        var iterator = started.stream.makeAsyncIterator()
        _ = await iterator.next()

        await session.cancel()
        gate.signal()
        await open.value

        // The root's attributes call is the one held open; the walk must not continue past it.
        #expect(files.attributeCalls == 1)
    }

    @Test func uncancelledScanWalksEveryChild() async {
        let files = WideFolder(children: 500) {}
        let scanner = Scanner(files: files)
        let session = session { urls, export, isCancelled in
            scanner.scan(urls, exportFolder: export, isCancelled: isCancelled)
        }
        let capture = capture
        await session.open([URL(filePath: "/root", directoryHint: .isDirectory)]) { capture }
        await session.untilIdle()

        #expect(files.attributeCalls == 501)
    }
}

/// One folder named `root` with `children` JPEG files. Counts attributes calls and runs `onFirstCall` once.
private final class WideFolder: FileAccess, Sendable {
    private let children: Int
    private let onFirstCall: @Sendable () -> Void
    private let calls = Mutex(0)
    var attributeCalls: Int { calls.withLock { $0 } }

    init(children: Int, onFirstCall: @escaping @Sendable () -> Void) {
        self.children = children
        self.onFirstCall = onFirstCall
    }

    func contentsOfDirectory(at url: URL) throws(FileAccessError) -> [URL] {
        (0..<children).map { url.appending(path: "img\($0).jpg") }
    }

    func attributes(of url: URL) throws(FileAccessError) -> FileAttributes {
        let call = calls.withLock { $0 += 1; return $0 }
        if call == 1 { onFirstCall() }
        let isRoot = url.lastPathComponent == "root"
        return FileAttributes(
            kind: isRoot ? .directory : .file, contentType: isRoot ? .notAnImage : .accepted(.jpeg),
            size: 10, fileIdentity: UInt64(call), volumeIdentity: 1)
    }

    func fileExists(at url: URL) -> Bool { true }
    func readData(at url: URL) throws(FileAccessError) -> Data { Data() }
    func isCaseSensitiveVolume(at url: URL) throws(FileAccessError) -> Bool { false }
    func markedOutput(at url: URL) throws(FileAccessError) -> MarkedOutput? { nil }
    func setOptimizationMark(_ mark: OptimizationMark, at url: URL) throws(FileAccessError) {}
    func writeTemporaryFile(_ data: Data, near url: URL) throws(FileAccessError) -> URL { url }
    func createDirectory(at url: URL) throws(FileAccessError) {}
    func moveItem(at source: URL, to destination: URL) throws(FileAccessError) {}
    func replaceItem(at original: URL, withItemAt replacement: URL) throws(FileAccessError) {}
    func replaceMarkedItem(
        at original: URL, withItemAt replacement: URL, expected: DestinationVersion
    ) throws(FileAccessError) {}
    func copyItem(at source: URL, to destination: URL) throws(FileAccessError) {}
    func removeItem(at url: URL) throws(FileAccessError) {}
    func hasTrash(forItemAt url: URL) -> Bool { true }
    func trashItem(at url: URL) throws(FileAccessError) {}
    func copyDatesAndTags(from source: URL, to destination: URL) throws(FileAccessError) {}
    func copyPermissions(from source: URL, to destination: URL) throws(FileAccessError) {}
}
