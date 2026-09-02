/**
 * AURA Screen-vs-Document Feature Diagnostic
 * ============================================
 * Extracts a WIDE feature set from a folder of real test images, at both
 * low (256px) and high (1024px) analysis resolution, and writes everything
 * to a CSV so you can build a real labeled dataset instead of pasting
 * logs one image at a time.
 *
 * Features captured per image:
 *   - hfEnergyScore        (1D-DCT high-frequency energy — your moiré proxy)
 *   - avgChromaticDispersion (your existing screen-subpixel proxy)
 *   - darkRatio / brightRatio / dispersionRatio
 *   - noiseEnergy          (from visualMLAnalyzer.js — Laplacian noise fingerprint)
 *   - blockVariance        (from visualMLAnalyzer.js — 8x8 block smoothness)
 *   - edgeDensity          (from visualMLAnalyzer.js — Sobel edge density)
 *   - chromaticScore       (from visualMLAnalyzer.js — lens aberration proxy)
 *   - colorStd, saturationMean, saturationStd (from visualMLAnalyzer.js)
 *
 * All of the above are computed at BOTH 256px and 1024px so you can see,
 * per-feature, whether resolution matters (some might, some might not —
 * we already know hfEnergyScore/dispersion barely benefited from 1024px).
 *
 * USAGE
 * -----
 *   1. Place this file in your backend/ folder (sibling to utils/).
 *   2. Put your test images in a folder, e.g. backend/test_images/
 *      Optionally name them with a "screen_" or "doc_" prefix
 *      (e.g. screen_terminal_dark_01.jpg, doc_book_cover_01.jpg) —
 *      the script will auto-infer ground truth labels from these prefixes.
 *      Anything without a recognized prefix is labeled "unknown".
 *   3. Run:
 *        node backend/test_screen_features_diagnostic.js backend/test_images
 *   4. Output CSV is written to backend/feature_dataset.csv — open in
 *      Excel/Sheets, or send it back for analysis.
 *
 * This script does NOT change any production detection logic — it's a
 * read-only diagnostic tool for building your labeled dataset.
 */

'use strict';

const fs = require('fs');
const path = require('path');
const sharp = require('sharp');

let analyzeVisualFeatures;
try {
  ({ analyzeVisualFeatures } = require('./utils/visualMLAnalyzer'));
} catch (err) {
  console.error('[FATAL] Could not load ./utils/visualMLAnalyzer.js — make sure this script sits in backend/ alongside the utils/ folder.');
  console.error(err.message);
  process.exit(1);
}

// ── Low-level helpers (self-contained, mirrors your existing proof.js/crypto.js logic) ──

const mean = (arr) => arr.reduce((a, b) => a + b, 0) / arr.length;

/**
 * Approximate 1D-DCT-style high-frequency energy score.
 * Computes row-sum and column-sum profiles of the grayscale image, runs a
 * simple discrete cosine transform on each, and measures what fraction of
 * total spectral energy sits in the upper half of the frequency range.
 * Screens' subpixel grids should, in principle, push energy into a higher
 * band than natural paper/document texture — this is what we're testing.
 */
const computeHfEnergyScore = (gray, width, height) => {
  const rowSums = new Float64Array(height);
  const colSums = new Float64Array(width);
  for (let y = 0; y < height; y++) {
    let rowSum = 0;
    for (let x = 0; x < width; x++) {
      rowSum += gray[y * width + x];
      colSums[x] += gray[y * width + x];
    }
    rowSums[y] = rowSum;
  }

  const dct1D = (signal) => {
    const N = signal.length;
    const out = new Float64Array(N);
    for (let k = 0; k < N; k++) {
      let sum = 0;
      for (let n = 0; n < N; n++) {
        sum += signal[n] * Math.cos((Math.PI / N) * (n + 0.5) * k);
      }
      out[k] = sum;
    }
    return out;
  };

  const rowDct = dct1D(rowSums);
  const colDct = dct1D(colSums);

  const energyRatio = (dctArr) => {
    let total = 0;
    let highFreq = 0;
    const half = Math.floor(dctArr.length / 2);
    for (let i = 1; i < dctArr.length; i++) { // skip DC term (i=0)
      const e = dctArr[i] * dctArr[i];
      total += e;
      if (i >= half) highFreq += e;
    }
    return total > 0 ? highFreq / total : 0;
  };

  const rowRatio = energyRatio(rowDct);
  const colRatio = energyRatio(colDct);
  return (rowRatio + colRatio) / 2;
};

/**
 * Chromatic dispersion proxy — mirrors your proof.js inline computation.
 * Measures diagonal-neighbor RGB channel divergence, a crude stand-in for
 * subpixel/halftone periodic color-channel splitting.
 */
const computeChromaticDispersion = (rgbData, width, height, channels) => {
  let darkPixels = 0, brightPixels = 0;
  let edgeEnergy = 0, chromaticDispersion = 0, totalBrightness = 0;
  const totalPixels = width * height;

  for (let i = 0; i < rgbData.length; i += channels) {
    const r = rgbData[i], g = rgbData[i + 1], b = rgbData[i + 2];
    const brightness = (r + g + b) / 3;
    totalBrightness += brightness;
    if (brightness < 110) darkPixels++;
    if (brightness > 130) brightPixels++;

    if (i >= channels * 2) {
      const pr = rgbData[i - channels], pg = rgbData[i - channels + 1], pb = rgbData[i - channels + 2];
      const prevBrightness = (pr + pg + pb) / 3;
      const diffLuma = Math.abs(brightness - prevBrightness);
      if (diffLuma > 10) edgeEnergy += diffLuma;

      const diffR = Math.abs(r - pr), diffG = Math.abs(g - pg), diffB = Math.abs(b - pb);
      chromaticDispersion += Math.abs(diffR - diffG) + Math.abs(diffG - diffB);
    }
  }

  const avgFrameBrightness = totalBrightness / totalPixels;
  const darkRatio = darkPixels / totalPixels;
  const brightRatio = brightPixels / totalPixels;
  const avgEdgeIntensity = edgeEnergy / (totalPixels || 1);
  const avgChromaticDispersion = chromaticDispersion / (totalPixels || 1);
  const dispersionRatio = avgChromaticDispersion / (avgEdgeIntensity || 1);

  return { avgFrameBrightness, darkRatio, brightRatio, avgEdgeIntensity, avgChromaticDispersion, dispersionRatio };
};

/**
 * Run the moiré/dispersion feature pair at a given target resolution.
 */
const extractAtResolution = async (imageBuffer, targetSize) => {
  const { data, info } = await sharp(imageBuffer)
    .resize(targetSize, targetSize, { fit: 'fill' })
    .removeAlpha()
    .raw()
    .toBuffer({ resolveWithObject: true });

  const { width, height, channels } = info;
  const pixelCount = width * height;
  const gray = new Float64Array(pixelCount);
  for (let i = 0; i < pixelCount; i++) {
    gray[i] = 0.299 * data[i * channels] + 0.587 * data[i * channels + 1] + 0.114 * data[i * channels + 2];
  }

  const hfEnergyScore = computeHfEnergyScore(gray, width, height);
  const dispersionStats = computeChromaticDispersion(data, width, height, channels);

  return { hfEnergyScore, ...dispersionStats };
};

/**
 * Infer ground-truth label from filename prefix, if present.
 */
const inferLabel = (filename) => {
  const lower = filename.toLowerCase();
  if (lower.startsWith('screen_')) return 'screen';
  if (lower.startsWith('doc_') || lower.startsWith('document_') || lower.startsWith('paper_') || lower.startsWith('book_')) return 'document';
  return 'unknown';
};

const CSV_HEADERS = [
  'filename', 'label',
  'lowRes_hfEnergyScore', 'lowRes_avgChromaticDispersion', 'lowRes_darkRatio', 'lowRes_brightRatio', 'lowRes_dispersionRatio',
  'hiRes_hfEnergyScore', 'hiRes_avgChromaticDispersion', 'hiRes_darkRatio', 'hiRes_brightRatio', 'hiRes_dispersionRatio',
  'noiseEnergy', 'blockVariance', 'edgeDensity', 'chromaticScore', 'colorStd', 'saturationMean', 'saturationStd', 'aiProbability',
];

const toCsvRow = (values) => values.map((v) => {
  if (v == null) return '';
  const s = String(v);
  return /[,"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}).join(',');

const run = async () => {
  const folderArg = process.argv[2];
  if (!folderArg) {
    console.error('Usage: node backend/test_screen_features_diagnostic.js <path_to_image_folder>');
    process.exit(1);
  }

  const folder = path.resolve(folderArg);
  if (!fs.existsSync(folder) || !fs.statSync(folder).isDirectory()) {
    console.error(`[FATAL] Folder not found: ${folder}`);
    process.exit(1);
  }

  const files = fs.readdirSync(folder).filter((f) => /\.(jpe?g|png)$/i.test(f));
  if (files.length === 0) {
    console.error(`[FATAL] No .jpg/.jpeg/.png files found in ${folder}`);
    process.exit(1);
  }

  console.log(`Found ${files.length} image(s). Extracting features...\n`);

  const rows = [CSV_HEADERS];

  for (const filename of files) {
    const filePath = path.join(folder, filename);
    const buffer = fs.readFileSync(filePath);
    const label = inferLabel(filename);

    try {
      const [lowRes, hiRes, visualFeatures] = await Promise.all([
        extractAtResolution(buffer, 256),
        extractAtResolution(buffer, 1024),
        analyzeVisualFeatures(buffer),
      ]);

      const row = [
        filename, label,
        lowRes.hfEnergyScore.toFixed(4), lowRes.avgChromaticDispersion.toFixed(4), lowRes.darkRatio.toFixed(4), lowRes.brightRatio.toFixed(4), lowRes.dispersionRatio.toFixed(4),
        hiRes.hfEnergyScore.toFixed(4), hiRes.avgChromaticDispersion.toFixed(4), hiRes.darkRatio.toFixed(4), hiRes.brightRatio.toFixed(4), hiRes.dispersionRatio.toFixed(4),
        visualFeatures.features.noiseEnergy, visualFeatures.features.blockVariance, visualFeatures.features.edgeDensity,
        visualFeatures.features.chromaticScore, visualFeatures.features.colorStd, visualFeatures.features.saturationMean, visualFeatures.features.saturationStd,
        visualFeatures.aiProbability,
      ];
      rows.push(row);

      console.log(`✓ ${filename} [${label}]`);
      console.log(`    lowRes  hf=${lowRes.hfEnergyScore.toFixed(3)}  disp=${lowRes.avgChromaticDispersion.toFixed(3)}`);
      console.log(`    hiRes   hf=${hiRes.hfEnergyScore.toFixed(3)}  disp=${hiRes.avgChromaticDispersion.toFixed(3)}`);
      console.log(`    visualML  noise=${visualFeatures.features.noiseEnergy}  blockVar=${visualFeatures.features.blockVariance}  edgeDensity=${visualFeatures.features.edgeDensity}  chromaticScore=${visualFeatures.features.chromaticScore}\n`);
    } catch (err) {
      console.error(`✗ ${filename} — FAILED: ${err.message}\n`);
    }
  }

  const outputPath = path.join(path.dirname(folder), 'feature_dataset.csv');
  const csvContent = rows.map(toCsvRow).join('\n');
  fs.writeFileSync(outputPath, csvContent, 'utf8');

  console.log(`\nDone. Wrote ${rows.length - 1} rows to: ${outputPath}`);
  console.log(`Rows with label "unknown" — rename those files with a screen_ or doc_ prefix and re-run, or edit the CSV by hand.`);
};

run().catch((err) => {
  console.error('[FATAL]', err);
  process.exit(1);
});
