/**
 * AURA PRNU Sensor Fingerprint Analyzer
 *
 * PRNU (Photo-Response Non-Uniformity) is a camera-sensor fingerprint.
 * A reference fingerprint is required for attribution: PRNU is not a
 * generic "camera noise" detector.
 *
 * The implementation uses a practical spatial-domain approximation:
 *   1. Convert images to grayscale luminance.
 *   2. Estimate the noise residual with a Gaussian low-pass subtraction.
 *   3. Normalize the residual by local intensity.
 *   4. Build a reference fingerprint by averaging reference residuals.
 *   5. Compare the target residual against the reference using Pearson
 *      correlation, with a small reliability score based on usable pixels.
 *
 * This intentionally returns UNAVAILABLE when no reference images are
 * supplied, so the decision engine cannot mistake missing calibration
 * data for evidence against authenticity.
 */

'use strict';

const sharp = require('sharp');

const DEFAULT_BLUR_SIGMA = 1.2;
const MIN_REFERENCE_IMAGES = 2;
const MIN_USABLE_PIXELS = 4096;
const EPSILON = 1e-6;

const clamp = (value, min, max) => Math.max(min, Math.min(max, value));

const mean = (values) => {
  if (!values.length) return 0;
  return values.reduce((sum, value) => sum + value, 0) / values.length;
};

const standardDeviation = (values, average) => {
  if (!values.length) return 0;
  const variance = values.reduce((sum, value) => {
    const delta = value - average;
    return sum + delta * delta;
  }, 0) / values.length;
  return Math.sqrt(variance);
};

const pearsonCorrelation = (a, b) => {
  const length = Math.min(a.length, b.length);
  if (length < MIN_USABLE_PIXELS) return null;

  let sumA = 0;
  let sumB = 0;
  let sumAA = 0;
  let sumBB = 0;
  let sumAB = 0;

  for (let i = 0; i < length; i++) {
    sumA += a[i];
    sumB += b[i];
    sumAA += a[i] * a[i];
    sumBB += b[i] * b[i];
    sumAB += a[i] * b[i];
  }

  const numerator = length * sumAB - sumA * sumB;
  const denominator = Math.sqrt(
    (length * sumAA - sumA * sumA) *
    (length * sumBB - sumB * sumB)
  );

  if (!Number.isFinite(denominator) || denominator < EPSILON) return null;
  return numerator / denominator;
};

const toLuminance = (raw, channels) => {
  const luminance = new Float32Array(raw.length / channels);

  for (let i = 0, p = 0; i < raw.length; i += channels, p++) {
    const r = raw[i];
    const g = raw[i + Math.min(1, channels - 1)];
    const b = raw[i + Math.min(2, channels - 1)];
    luminance[p] = 0.299 * r + 0.587 * g + 0.114 * b;
  }

  return luminance;
};

const extractLuminance = async (imageBuffer, width, height) => {
  const pipeline = sharp(imageBuffer)
    .resize(width, height, { fit: 'fill', withoutEnlargement: false })
    .removeAlpha()
    .greyscale()
    .raw();

  const { data, info } = await pipeline.toBuffer({ resolveWithObject: true });
  return { luminance: new Float32Array(data), width: info.width, height: info.height };
};

const estimateNoiseResidual = async (imageBuffer, options = {}) => {
  const metadata = await sharp(imageBuffer).metadata();
  const width = options.width || metadata.width;
  const height = options.height || metadata.height;

  if (!width || !height) {
    throw new Error('Unable to determine image dimensions for PRNU analysis');
  }

  const { data, info } = await sharp(imageBuffer)
    .resize(width, height, { fit: 'fill', withoutEnlargement: false })
    .removeAlpha()
    .raw()
    .toBuffer({ resolveWithObject: true });

  const channels = info.channels;
  const luminance = toLuminance(data, channels);

  // Gaussian blur acts as a low-frequency scene estimate.
  const blurred = await sharp(Buffer.from(luminance.buffer), {
    raw: { width, height, channels: 1 },
  })
    .blur(options.blurSigma || DEFAULT_BLUR_SIGMA)
    .raw()
    .toBuffer();

  const residual = new Float32Array(luminance.length);

  for (let i = 0; i < luminance.length; i++) {
    const intensity = Math.max(luminance[i], 8);
    // PRNU is multiplicative, so normalize sensor residual by scene intensity.
    residual[i] = (luminance[i] - blurred[i]) / intensity;
  }

  return { residual, luminance, width, height };
};

const buildReferenceFingerprint = async (referenceBuffers, options = {}) => {
  if (!Array.isArray(referenceBuffers) || referenceBuffers.length < MIN_REFERENCE_IMAGES) {
    return null;
  }

  const targetWidth = options.width;
  const targetHeight = options.height;
  const residuals = [];

  for (const buffer of referenceBuffers) {
    if (!Buffer.isBuffer(buffer) || buffer.length === 0) continue;
    try {
      const result = await estimateNoiseResidual(buffer, {
        width: targetWidth,
        height: targetHeight,
        blurSigma: options.blurSigma,
      });
      residuals.push(result);
    } catch (_) {
      // Ignore an individual unusable reference; the caller still gets
      // a reliable "insufficient reference data" result if needed.
    }
  }

  if (residuals.length < MIN_REFERENCE_IMAGES) return null;

  const pixelCount = residuals[0].residual.length;
  const fingerprint = new Float32Array(pixelCount);
  const validCount = new Uint16Array(pixelCount);

  for (const item of residuals) {
    for (let i = 0; i < pixelCount; i++) {
      const value = item.residual[i];
      if (Number.isFinite(value)) {
        fingerprint[i] += value;
        validCount[i]++;
      }
    }
  }

  let usable = 0;
  for (let i = 0; i < pixelCount; i++) {
    if (validCount[i] > 0) {
      fingerprint[i] /= validCount[i];
      usable++;
    }
  }

  return {
    fingerprint,
    width: residuals[0].width,
    height: residuals[0].height,
    referenceCount: residuals.length,
    usablePixels: usable,
  };
};

/**
 * Analyze an image against a reference PRNU fingerprint.
 *
 * @param {Buffer} targetBuffer
 * @param {Buffer[]} referenceBuffers - >=2 images from the claimed same camera
 * @param {object} options
 * @returns {Promise<object>}
 */
const analyzePRNU = async (targetBuffer, referenceBuffers = [], options = {}) => {
  if (!Buffer.isBuffer(targetBuffer) || targetBuffer.length === 0) {
    return {
      available: false,
      status: 'INVALID_INPUT',
      reason: 'Target image is missing or invalid.',
    };
  }

  if (!Array.isArray(referenceBuffers) || referenceBuffers.length < MIN_REFERENCE_IMAGES) {
    return {
      available: false,
      status: 'UNAVAILABLE',
      reason: 'PRNU attribution requires at least two reference images from the claimed camera.',
      referenceCount: Array.isArray(referenceBuffers) ? referenceBuffers.length : 0,
    };
  }

  try {
    const targetMeta = await sharp(targetBuffer).metadata();
    const width = targetMeta.width;
    const height = targetMeta.height;

    if (!width || !height) {
      return {
        available: false,
        status: 'INVALID_INPUT',
        reason: 'Target image dimensions are unavailable.',
      };
    }

    const reference = await buildReferenceFingerprint(referenceBuffers, {
      width,
      height,
      blurSigma: options.blurSigma,
    });

    if (!reference) {
      return {
        available: false,
        status: 'INSUFFICIENT_REFERENCE_DATA',
        reason: 'Fewer than two usable reference images were available.',
      };
    }

    const target = await estimateNoiseResidual(targetBuffer, {
      width: reference.width,
      height: reference.height,
      blurSigma: options.blurSigma,
    });

    const correlation = pearsonCorrelation(
      target.residual,
      reference.fingerprint
    );

    if (correlation === null) {
      return {
        available: false,
        status: 'LOW_SIGNAL',
        reason: 'The target/reference residuals did not contain enough usable variation.',
        referenceCount: reference.referenceCount,
        usablePixels: reference.usablePixels,
      };
    }

    // Correlation is evidence, not a calibrated probability. Keep the
    // normalized score explicitly named "similarity" to avoid overclaiming.
    const similarity = clamp((correlation + 1) / 2, 0, 1);
    const reliability = clamp(
      Math.min(1, reference.usablePixels / Math.max(MIN_USABLE_PIXELS, width * height * 0.1)),
      0,
      1
    );

    return {
      available: true,
      status: 'ANALYZED',
      method: 'PRNU_SPATIAL_RESIDUAL_CORRELATION',
      correlation,
      similarity,
      reliability,
      referenceCount: reference.referenceCount,
      usablePixels: reference.usablePixels,
      dimensions: { width: reference.width, height: reference.height },
      interpretation:
        correlation >= 0.30
          ? 'STRONG_SENSOR_FINGERPRINT_MATCH'
          : correlation >= 0.15
            ? 'POSSIBLE_SENSOR_FINGERPRINT_MATCH'
            : 'NO_STRONG_SENSOR_FINGERPRINT_MATCH',
    };
  } catch (error) {
    return {
      available: false,
      status: 'ERROR',
      reason: error.message,
    };
  }
};

module.exports = {
  analyzePRNU,
  buildReferenceFingerprint,
};
