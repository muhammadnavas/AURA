# Changelog

## New: PRNU Camera-Fingerprint Feature

Adds sensor-level device identification (Photo Response Non-Uniformity) to AURA.

**New files**
- `backend/controllers/prnu.js` — `/api/prnu/*` proxy handlers (health/enroll/match)
- `backend/routes/prnu.js` — Express routes for the PRNU endpoints
- `backend/utils/prnuClient.js` — HTTP client to the Python PRNU service (with graceful degradation and URL normalization)
- `prnu-service/` — Python FastAPI microservice (`main.py`, `prnu.py`, `requirements.txt`)

**Wiring**
- `backend/server.js` — mounts `/api/prnu`, adds endpoints to the API docs
- `backend/config/config.js` — adds `prnuServiceUrl` and `prnuServiceTimeoutMs`
- `backend/.env.example` — adds `PRNU_SERVICE_URL` / `PRNU_SERVICE_TIMEOUT_MS`
- `backend/middleware/validation.js` — adds `validatePrnuEnroll` / `validatePrnuMatch`
- `frontend/src/services/api.js` — adds `enrollPrnu`, `matchPrnu`, `prnuHealth`
- `frontend/src/screens/CaptureScreen.js` — buffers 3 captures, auto-enrolls, then sensor-matches each shot
- `frontend/src/screens/ResultScreen.js` — adds the `PrnuResultCard` (NCC/PCE/same-device display)

## Forensics Fixes

1. **Verification bypass closed** (`backend/controllers/verify.js`)
   - Submitting only a Proof ID (no image hash) no longer sets `isExactMatch = true`; it now sets `false`, so it cannot auto-pass as GREEN / 99.7%.

2. **Missing-sensor scoring fixed** (`backend/utils/crypto.js`)
   - Absent magnetometer/light telemetry now fails screen defense (RED, score capped at 40) instead of defaulting to "passed" and awarding points.

3. **ELA false positives fixed** (`backend/utils/elaAnalyzer.js`)
   - Recompression changed to 75% quality with continuous sigmoid scoring (was 90% + hard thresholds). Real smartphone JPEGs are no longer flagged ~85% AI.

4. **Visual analyzer fixed** (`backend/utils/visualMLAnalyzer.js`)
   - Noise and chromatic features are now measured at native resolution on a 512px center crop instead of force-resizing to 256x256.

## Deployment

- Added `render.yaml` Blueprint deploying `aura-backend` (Node) and `aura-prnu` (Python).
- Made `prnuClient.js` accept scheme-less `host:port` base URLs for Render's internal networking (then switched to the public URL for free-tier reliability).
- EAS config (`frontend/app.json`, `frontend/eas.json`) repointed to the `varsshini04` Expo account and the new deployed backend.
