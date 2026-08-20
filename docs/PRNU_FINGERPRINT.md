# PRNU Camera Fingerprinting

Photo Response Non-Uniformity (PRNU) is a sensor-level forensic technique. Every camera sensor has microscopic manufacturing inconsistencies that leave a unique, stable "noise fingerprint" on every photo it takes. AURA uses this to prove that a given image was captured by a **specific physical device** — something AI-generated images cannot reproduce.

---

## Architecture

The fingerprinting work is delegated to a separate **Python microservice** because the math (FFT cross-correlation, denoising) needs `numpy` and `OpenCV`, which are impractical to run in the Node backend.

```
Mobile App (CaptureScreen)
   │  buffer 3+ raw captures
   ▼
Node Backend  POST /api/prnu/enroll | /api/prnu/match
   │  proxy (backend/utils/prnuClient.js)
   ▼
Python PRNU Service  (prnu-service/)
   │  noise residual + FFT matching
   ▼
Fingerprint storage  prnu_data/<deviceId>.npy
```

---

## How it works

### Enrollment (3+ images)

1. The frontend buffers raw base64 captures until it has 3 from the same device.
2. It calls `POST /api/prnu/enroll` with `{ deviceId, images: [base64, ...] }`.
3. The backend validates and proxies to `POST /prnu/enroll` on the Python service.
4. For each image the Python service:
   - center-crops to 512x512 and converts to grayscale,
   - denoises with `cv2.fastNlMeansDenoising` (Gaussian fallback),
   - computes the noise residual `img - denoised`,
   - zero-means rows and columns to suppress scene content.
5. The residuals are averaged and L2-normalized into a single fingerprint, saved as `prnu_data/<deviceId>.npy`.

### Matching

1. The frontend calls `POST /api/prnu/match` with `{ deviceId, image }`.
2. The Python service extracts the noise residual of the image and cross-correlates it with the stored fingerprint via FFT.
3. It reports:
   - **NCC** — normalized cross-correlation of the peak (`>= 0.02` indicates same device).
   - **PCE** — peak-to-correlation energy (`>= 60.0` indicates same device).
   - **same_device** — `ncc >= 0.02 || pce >= 60.0`.

---

## API

### `GET /api/prnu/health`
```json
{ "success": true, "available": true, "status": 200, "fingerprints_enrolled": 0 }
```

### `POST /api/prnu/enroll`
Request: `{ "deviceId": "DEVICE_...", "images": ["<base64>", ...] }` (min 3)

Response: `{ "success": true, "device_id": "...", "enrolled_images": 3, "fingerprint_shape": [512, 512] }`

### `POST /api/prnu/match`
Request: `{ "deviceId": "DEVICE_...", "image": "<base64>" }`

Response: `{ "success": true, "ncc": 0.031, "pce": 84.2, "same_device": true }`

---

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `PRNU_SERVICE_URL` | `http://localhost:8000` | Python service URL (backend side) |
| `PRNU_SERVICE_TIMEOUT_MS` | `45000` | Request timeout |
| `PRNU_DATA_DIR` | `prnu_data` | Fingerprint storage dir (service side) |

The backend client (`backend/utils/prnuClient.js`) normalizes the base URL, so it accepts `https://...`, `http://...`, or a scheme-less `service:10000` hostport.

**Graceful degradation:** every PRNU call returns `{ available: false, error }` if the service is unreachable instead of throwing, so the rest of the verification pipeline keeps working without the microservice.

---

## Deployment

The Render Blueprint (`render.yaml`) deploys the Python service as `aura-prnu` and the backend as `aura-backend`, wiring `PRNU_SERVICE_URL` between them. See the [README](../README.md).

---

## Known limitations

- **Free-tier sleep:** on Render's free plan the service spins down after ~15 min of inactivity, wiping in-memory fingerprints. Re-enroll after a cold start, or attach a persistent disk (the service supports `PRNU_DATA_DIR`).
- **Enrollment quality:** fingerprints are more reliable when the 3 enrollment photos contain texture/detail (different scenes) rather than a flat, uniform surface.
- **Thresholds:** `NCC_THRESHOLD = 0.02` and `PCE_THRESHOLD = 60.0` are conservative defaults in `prnu.py`; tune them per camera model if needed.
