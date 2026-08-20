const express = require('express');
const router = express.Router();
const {
  validatePrnuEnroll,
  validatePrnuMatch,
  handleValidationErrors,
} = require('../middleware/validation');
const {
  prnuServiceHealth,
  enrollPrnu,
  matchPrnu,
} = require('../controllers/prnu');

/**
 * GET /api/prnu/health
 * Report PRNU service availability
 */
router.get('/health', prnuServiceHealth);

/**
 * POST /api/prnu/enroll
 * Build a camera sensor fingerprint from >= 3 images
 */
router.post('/enroll', validatePrnuEnroll, handleValidationErrors, enrollPrnu);

/**
 * POST /api/prnu/match
 * Match an image against an enrolled fingerprint
 */
router.post('/match', validatePrnuMatch, handleValidationErrors, matchPrnu);

module.exports = router;
