/**
 * PRNU camera-fingerprint client.
 *
 * Proxies requests to the standalone Python PRNU service (FastAPI + numpy/OpenCV).
 * The Node backend does not implement PRNU itself — it delegates to this service
 * which exposes:
 *   POST /prnu/enroll  { device_id, images: [base64, ...] }  -> builds fingerprint
 *   POST /prnu/match   { device_id, image: base64 }          -> same_device score
 *   GET  /health
 *
 * Every call degrades gracefully: if the service is unreachable we return
 * `{ available: false, error }` instead of throwing, so the rest of the
 * verification pipeline keeps working without the PRNU microservice.
 */

'use strict';

const config = require('../config/config');
const logger = require('./logger');

// Normalize the PRNU base URL: allow scheme-less values (e.g. Render's
// internal `service-name:10000` hostport) by prepending http:// when needed.
const PRNU_BASE_URL = (() => {
  const raw = (config.prnuServiceUrl || 'http://localhost:8000').trim().replace(/\/+$/, '');
  return /^https?:\/\//i.test(raw) ? raw : `http://${raw}`;
})();

const fetchWithTimeout = async (url, options = {}, timeoutMs) => {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(url, { ...options, signal: controller.signal });
    return response;
  } finally {
    clearTimeout(timer);
  }
};

/**
 * Perform a request against the PRNU service and normalize the result.
 * @returns {Promise<{ available: boolean, status: number|null, data: object|null, error?: string }>}
 */
const requestPrnu = async (path, body) => {
  const url = `${PRNU_BASE_URL}${path}`;
  try {
    const response = await fetchWithTimeout(
      url,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      },
      config.prnuServiceTimeoutMs
    );

    let data = null;
    try {
      data = await response.json();
    } catch {
      data = null;
    }

    if (!response.ok) {
      const detail = data?.detail || data?.message || `upstream status ${response.status}`;
      logger.warn(`[PRNU] ${path} failed (${response.status}): ${detail}`);
      return { available: true, status: response.status, data, error: String(detail) };
    }

    return { available: true, status: response.status, data };
  } catch (err) {
    const reason = err?.name === 'AbortError' ? 'timeout' : err?.message;
    logger.warn(`[PRNU] Service unreachable at ${config.prnuServiceUrl}: ${reason}`);
    return { available: false, status: null, data: null, error: reason };
  }
};

/**
 * GET /health on the PRNU service.
 */
const prnuHealth = async () => {
  try {
    const response = await fetchWithTimeout(
      `${PRNU_BASE_URL}/health`,
      { method: 'GET' },
      config.prnuServiceTimeoutMs
    );
    if (!response.ok) {
      return { available: false, status: response.status, data: null, error: `upstream status ${response.status}` };
    }
    const data = await response.json();
    return { available: true, status: response.status, data };
  } catch (err) {
    const reason = err?.name === 'AbortError' ? 'timeout' : err?.message;
    return { available: false, status: null, data: null, error: reason };
  }
};

/**
 * Enroll a camera fingerprint from >= 3 images of the same sensor.
 */
const prnuEnroll = (deviceId, images) =>
  requestPrnu('/prnu/enroll', { device_id: deviceId, images });

/**
 * Match a single image against an enrolled fingerprint.
 */
const prnuMatch = (deviceId, image) =>
  requestPrnu('/prnu/match', { device_id: deviceId, image });

module.exports = { prnuHealth, prnuEnroll, prnuMatch };
