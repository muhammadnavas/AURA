const sharp = require('sharp');
const { analyzeBurstSensorConsistency } = require('../utils/prnuAnalyzer');

const makeFrame = async (offset = 0) => {
  const width = 128;
  const height = 128;
  const raw = Buffer.alloc(width * height * 3);
  for (let i = 0; i < raw.length; i += 3) {
    const x = (i / 3) % width;
    const y = Math.floor((i / 3) / width);
    const base = 90 + ((x * 7 + y * 11) % 40);
    const noise = ((x * 13 + y * 17 + offset) % 7) - 3;
    raw[i] = Math.max(0, Math.min(255, base + noise));
    raw[i + 1] = Math.max(0, Math.min(255, base + noise + 2));
    raw[i + 2] = Math.max(0, Math.min(255, base + noise - 2));
  }
  return sharp(raw, { raw: { width, height, channels: 3 } }).jpeg({ quality: 95 }).toBuffer();
};

describe('Burst sensor consistency analyzer', () => {
  test('requires three frames', async () => {
    const result = await analyzeBurstSensorConsistency([]);
    expect(result.status).toBe('INSUFFICIENT_BURST_DATA');
  });

  test('analyzes a three-frame burst without producing an authenticity verdict', async () => {
    const frames = await Promise.all([makeFrame(0), makeFrame(1), makeFrame(2)]);
    const result = await analyzeBurstSensorConsistency(frames);

    expect(result.available).toBe(true);
    expect(result.status).toBe('ANALYZED');
    expect(result.method).toBe('BURST_SENSOR_NOISE_CONSISTENCY');
    expect(result.frameCount).toBe(3);
    expect(typeof result.medianCorrelation).toBe('number');
    expect(typeof result.consistencyScore).toBe('number');
    expect(result.consistencyScore).toBeGreaterThanOrEqual(0);
    expect(result.consistencyScore).toBeLessThanOrEqual(1);
  });
});
