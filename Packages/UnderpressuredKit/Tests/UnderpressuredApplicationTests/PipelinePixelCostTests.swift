import Foundation
import Synchronization
import Testing
import QueueTestSupport

@testable import UnderpressuredCore
@testable import UnderpressuredApplication

/// The pipeline reserves the codec's cost, computed from the same plans it later transforms and encodes with.
struct PipelinePixelCostTests {
    /// Delegates to FakeCodec and reports a scripted cost.
    final class CostingCodec: ImageCodec, Sendable {
        let fake: FakeCodec
        init(fake: FakeCodec) { self.fake = fake }
        let asked = Mutex<[(ImageInfo, TransformPlan, EncodePlan)]>([])

        func inspect(_ data: Data) async throws(CodecError) -> ImageInfo { try await fake.inspect(data) }
        func decode(_ data: Data) async throws(CodecError) -> FakeCodec.Image { try await fake.decode(data) }
        func transform(_ image: FakeCodec.Image, _ plan: TransformPlan) async throws(CodecError) -> FakeCodec.Image {
            try await fake.transform(image, plan)
        }
        func encode(_ image: FakeCodec.Image, _ plan: EncodePlan) async throws(CodecError) -> EncodedImage {
            try await fake.encode(image, plan)
        }
        func pixelCost(of info: ImageInfo, transform: TransformPlan, encode: EncodePlan) -> Int {
            asked.withLock { $0.append((info, transform, encode)) }
            return 12_345
        }
    }

    @Test func reservesTheCodecCostWithTheEncodePlans() async {
        let files = InMemoryFileAccess()
        let source = URL(filePath: "/in/a.png")
        files.addFile(source, data: Data(repeating: 7, count: 1000), contentType: .png)
        let fake = FakeCodec()
        let codec = CostingCodec(fake: fake)
        let settings = EffectiveSettings(quality: 70, lossless: false, resizeRule: .maxLongEdge(50), keepMetadata: true)
        let batch = Batch(settings: settings, outputFormat: .png, destination: .replaceOriginals(moveToTrash: false),
                          items: [Item(source: source, droppedRoot: nil)])
        let reserved = Mutex<[Int]>([])
        let gate = StageGate(
            enter: { _ throws(CancellationError) in },
            reservePixels: { pixels throws(CancellationError) in reserved.withLock { $0.append(pixels) } })

        _ = await Pipeline(fileAccess: files, codec: codec)
            .run(batch.items[0], in: batch.context, executionContext: QueueExecutionContext(), gate: gate)

        #expect(reserved.withLock { $0 } == [12_345])
        let asked = codec.asked.withLock { $0 }
        #expect(asked.count == 1)
        let used = fake.calls.compactMap { call -> (TransformPlan?, EncodePlan?)? in
            switch call {
            case .transform(_, let plan): (plan, nil)
            case .encode(_, let plan): (nil, plan)
            default: nil
            }
        }
        #expect(asked.first?.1 == used.compactMap(\.0).first)
        #expect(asked.first?.2 == used.compactMap(\.1).first)
    }
}
