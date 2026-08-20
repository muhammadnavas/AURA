const sharp = require('sharp');

/**
 * Error Level Analysis (ELA) for AI image detection.
 *
 * Recompresses an image at a DISTANT quality level (75%) and measures the
 * pixel-level difference.  The recompression quality is deliberately far from
 * typical camera JPEG quality (80-95%) so that real smartphone photos still
 * produce meaningful residuals rather than near-zero variance.
 *
 * Scoring uses a continuous sigmoid curve instead of hard step thresholds
 * to avoid abrupt probability jumps at boundary values.
 *
 * @param {Buffer} imageBuffer
 * @returns {Promise<Object>} ELA metrics
 */

const ELA_RECOMPRESSION_QUALITY = 75;
const ELA_RESIZE_WIDTH = 800;

const sigmoid = (x) => 1 / (1 + Math.exp(-x));

const analyzeELA = async (imageBuffer) => {
  try {
    const originalImage = sharp(imageBuffer).resize({ width: ELA_RESIZE_WIDTH, withoutEnlargement: true });
    const { data: origData, info: origInfo } = await originalImage
      .ensureAlpha()
      .raw()
      .toBuffer({ resolveWithObject: true });

    const recompressedBuffer = await sharp(imageBuffer)
      .resize({ width: ELA_RESIZE_WIDTH, withoutEnlargement: true })
      .jpeg({ quality: ELA_RECOMPRESSION_QUALITY, force: true })
      .toBuffer();

    const { data: recompData } = await sharp(recompressedBuffer)
      .ensureAlpha()
      .raw()
      .toBuffer({ resolveWithObject: true });

    let diffSum = 0;
    let diffSqSum = 0;
    let maxDiff = 0;
    
    for (let i = 0; i < origData.length; i += 4) {
      const diffR = Math.abs(origData[i] - recompData[i]);
      const diffG = Math.abs(origData[i+1] - recompData[i+1]);
      const diffB = Math.abs(origData[i+2] - recompData[i+2]);
      
      const pixelDiff = (diffR + diffG + diffB) / 3;
      
      diffSum += pixelDiff;
      diffSqSum += pixelDiff * pixelDiff;
      if (pixelDiff > maxDiff) maxDiff = pixelDiff;
    }

    const numPixels = origData.length / 4;
    const meanError = diffSum / numPixels;
    const variance = (diffSqSum / numPixels) - (meanError * meanError);

    // Continuous scoring using dual-sigmoid model:
    //
    // Real camera photos recompressed from ~90% to 75% produce moderate variance
    // (typically 1.0–3.0).  Extremes in either direction are suspicious:
    //
    //   Very low variance (< 0.5):  Image was already at or near the recompression
    //     quality, OR was generated losslessly (PNG/TIFF from AI).  Mildly suspicious
    //     but NOT a hard 85% — many real PNGs (screenshots, scans) land here too.
    //
    //   Very high variance (> 5.0):  Unusual block-boundary artifacts from splicing
    //     or aggressive AI post-processing.
    //
    // The sigmoid maps the distance from the "normal" center (variance ≈ 2.0) to
    // a 0–1 AI probability, with a gentle slope so edge cases get moderate scores
    // rather than extreme ones.

    let aiProbability;
    let anomalyType;

    if (variance < 0.5) {
      // Suspiciously smooth — possible AI or same-quality recompression
      // sigmoid centered at 0.25, steepness 4: variance=0 → ~0.73, variance=0.5 → ~0.5
      aiProbability = sigmoid((0.25 - variance) * 4) * 0.75;
      anomalyType = variance < 0.15 ? 'abnormally_smooth' : 'low_variance';
    } else if (variance > 4.0) {
      // High-frequency artifacts — possible splicing or AI post-processing
      // sigmoid centered at 5.0, steepness 1.5: variance=4 → ~0.18, variance=6 → ~0.82
      aiProbability = sigmoid((variance - 5.0) * 1.5) * 0.85;
      anomalyType = variance > 6.0 ? 'high_frequency_artifacts' : 'elevated_variance';
    } else if (variance > 3.0) {
      // Mildly elevated — worth noting but not conclusive
      aiProbability = 0.15 + 0.20 * ((variance - 3.0) / 1.0);
      anomalyType = 'suspicious_variance';
    } else {
      // Normal range (0.5–3.0) — consistent with real camera photos
      aiProbability = 0.10;
      anomalyType = 'normal';
    }

    aiProbability = Math.max(0.05, Math.min(0.95, aiProbability));

    return {
      success: true,
      metrics: {
        meanError,
        variance,
        maxDiff,
      },
      aiProbability,
      anomalyType,
    };
  } catch (err) {
    console.error('ELA Analysis error:', err);
    return { success: false, error: err.message };
  }
};

module.exports = { analyzeELA };
