import os
from pathlib import Path
from threading import Lock

import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator

from prnu import (
    decode_image,
    extract_noise_residual,
    estimate_fingerprint,
    match,
    safe_device_id,
    CROP_SIZE,
)

MIN_ENROLLMENT_IMAGES = 3
DATA_DIR = Path(os.environ.get("PRNU_DATA_DIR", "prnu_data"))

app = FastAPI(title="PRNU Camera Fingerprinting")

_cache: dict[str, np.ndarray] = {}
_lock = Lock()


class EnrollRequest(BaseModel):
    device_id: str
    images: list[str]

    @field_validator("device_id")
    @classmethod
    def validate_device_id(cls, v: str) -> str:
        sanitized = safe_device_id(v)
        if not sanitized:
            raise ValueError("device_id must contain at least one valid character")
        return sanitized


class MatchRequest(BaseModel):
    device_id: str
    image: str

    @field_validator("device_id")
    @classmethod
    def validate_device_id(cls, v: str) -> str:
        sanitized = safe_device_id(v)
        if not sanitized:
            raise ValueError("device_id must contain at least one valid character")
        return sanitized


def _fingerprint_path(device_id: str) -> Path:
    return DATA_DIR / f"{device_id}.npy"


def _load_fingerprint(device_id: str) -> np.ndarray | None:
    with _lock:
        if device_id in _cache:
            return _cache[device_id]
    path = _fingerprint_path(device_id)
    if not path.exists():
        return None
    fp = np.load(path)
    with _lock:
        _cache[device_id] = fp
    return fp


@app.post("/prnu/enroll")
def enroll(req: EnrollRequest):
    if len(req.images) < MIN_ENROLLMENT_IMAGES:
        raise HTTPException(
            status_code=400,
            detail=f"At least {MIN_ENROLLMENT_IMAGES} images required, got {len(req.images)}",
        )

    residuals = []
    for i, img_b64 in enumerate(req.images):
        try:
            img = decode_image(img_b64, CROP_SIZE)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to decode image {i}: {e}",
            )
        residuals.append(extract_noise_residual(img))

    fingerprint = estimate_fingerprint(residuals)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    np.save(_fingerprint_path(req.device_id), fingerprint)
    with _lock:
        _cache[req.device_id] = fingerprint

    return {
        "device_id": req.device_id,
        "enrolled_images": len(req.images),
        "fingerprint_shape": list(fingerprint.shape),
    }


@app.post("/prnu/match")
def match_endpoint(req: MatchRequest):
    fingerprint = _load_fingerprint(req.device_id)
    if fingerprint is None:
        raise HTTPException(
            status_code=404,
            detail=f"No fingerprint enrolled for device '{req.device_id}'",
        )

    try:
        img = decode_image(req.image, CROP_SIZE)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to decode image: {e}")

    residual = extract_noise_residual(img)
    result = match(residual, fingerprint)

    return {
        "device_id": req.device_id,
        "ncc": result["ncc"],
        "pce": result["pce"],
        "same_device": result["same_device"],
    }


@app.get("/health")
def health():
    enrolled = 0
    if DATA_DIR.exists():
        enrolled = len(list(DATA_DIR.glob("*.npy")))
    return {
        "status": "ok",
        "fingerprints_enrolled": enrolled,
    }
