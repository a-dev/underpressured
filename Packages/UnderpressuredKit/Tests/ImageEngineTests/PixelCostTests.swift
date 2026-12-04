import UnderpressuredApplication
import Testing
import UnderpressuredCore
@testable import ImageEngine

/// The palette search scores with SSIMULACRA2 at ~152 B per output pixel, so it reserves more of the budget.
@Suite struct PixelCostTests {
    private let codec = NativeCodec()
    private let photo = ImageInfo(format: .png, pixelWidth: 4000, pixelHeight: 2000)

    private func cost(
        _ info: ImageInfo, _ format: WritableFormat, quality: Int = 70, lossless: Bool = false,
        resize: ResizeRule = .none
    ) -> Int {
        codec.pixelCost(
            of: info, transform: TransformPlan(resizeRule: resize, flattenOntoWhite: format == .jpeg),
            encode: EncodePlan(format: format, quality: .clamping(quality), lossless: lossless, keepMetadata: false))
    }

    @Test func jpegAndLosslessPNGReserveTheSourcePixels() {
        #expect(cost(photo, .jpeg) == 8_000_000)
        #expect(cost(photo, .jpeg, lossless: true) == 8_000_000)
        #expect(cost(photo, .png, lossless: true) == 8_000_000)
        #expect(cost(photo, .png, quality: PNGPalette.losslessQuality) == 8_000_000)
    }

    @Test func paletteReservesSixUnitsPerPixelWithoutResize() {
        #expect(cost(photo, .png) == 8_000_000 * 6)
    }

    @Test func paletteWeightsTheResizedOutput() {
        // 4000 x 2000 to a 1000 px long edge is 1000 x 500 output pixels.
        #expect(cost(photo, .png, resize: .maxLongEdge(1000)) == 8_000_000 + 5 * 500_000)
    }

    @Test func hostileDimensionsSaturateInsteadOfTrapping() {
        let huge = ImageInfo(format: .png, pixelWidth: Int(Int32.max), pixelHeight: Int(Int32.max))
        #expect(cost(huge, .png) == .max)
    }
}
