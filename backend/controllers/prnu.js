const logger = require('../utils/logger');
const { prnuHealth, prnuEnroll, prnuMatch } = require('../utils/prnuClient');

/**
 * GET /api/prnu/health
 * Report PRNU service availability.
 */
const prnuServiceHealth = async (req, res) => {
  const result = await prnuHealth();
  res.json({
    success: result.available,
    available: result.available,
    status: result.status,
    fingerprints_enrolled: result.data?.fingerprints_enrolled ?? 0,
    error: result.error || null,
  });
};

/**
 * POST /api/prnu/enroll
 * Proxy enrollment to the PRNU service.
 * Body: { deviceId, images: [base64, ...] }
 */
const enrollPrnu = async (req, res) => {
  const { deviceId, images } = req.body;

  const result = await prnuEnroll(deviceId, images);

  if (!result.available) {
    logger.warn('[PRNU] Enrollment skipped — service unavailable');
    return res.status(503).json({
      success: false,
      available: false,
      message: 'PRNU service unavailable',
      error: result.error,
    });
  }

  if (result.status !== 200) {
    return res.status(result.status === 400 ? 400 : 502).json({
      success: false,
      available: true,
      message: result.error || 'PRNU enrollment failed',
    });
  }

  res.json({
    success: true,
    available: true,
    device_id: result.data.device_id,
    enrolled_images: result.data.enrolled_images,
    fingerprint_shape: result.data.fingerprint_shape,
  });
};

/**
 * POST /api/prnu/match
 * Proxy match to the PRNU service.
 * Body: { deviceId, image }
 */
const matchPrnu = async (req, res) => {
  const { deviceId, image } = req.body;

  const result = await prnuMatch(deviceId, image);

  if (!result.available) {
    logger.warn('[PRNU] Match skipped — service unavailable');
    return res.status(503).json({
      success: false,
      available: false,
      message: 'PRNU service unavailable',
      error: result.error,
    });
  }

  if (result.status === 404) {
    return res.status(404).json({
      success: false,
      available: true,
      enrolled: false,
      message: 'No fingerprint enrolled for this device',
    });
  }

  if (result.status !== 200) {
    return res.status(502).json({
      success: false,
      available: true,
      message: result.error || 'PRNU match failed',
    });
  }

  res.json({
    success: true,
    available: true,
    enrolled: true,
    device_id: result.data.device_id,
    ncc: result.data.ncc,
    pce: result.data.pce,
    same_device: result.data.same_device,
  });
};

module.exports = { prnuServiceHealth, enrollPrnu, matchPrnu };
