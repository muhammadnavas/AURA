import re
import base64
import io

import numpy as np
import cv2
from PIL import Image


CROP_SIZE = 512
NCC_THRESHOLD = 0.02
PCE_THRESHOLD = 60.0
PEAK_EXCLUSION_WINDOW = 22
MAX_DEVICE_ID_LEN = 64
DEVICE_ID_PATTERN = re.compile(r"[^A-Za-z0-9_\-]")


def _center_crop(img: np.ndarray, size: int = CROP_SIZE) -> np.ndarray:
    h, w = img.shape[:2]
    if h < size or w < size:
        raise ValueError(
            f"Image dimensions {w}x{h} are smaller than crop size {size}x{size}"
        )
    y = (h - size) // 2
    x = (w - size) // 2
    return img[y : y + size, x : x + size]


def decode_image(data: str, size: int = CROP_SIZE) -> np.ndarray:
    if "," in data:
        data = data.split(",", 1)[1]
    raw = base64.b64decode(data)
    pil_img = Image.open(io.BytesIO(raw)).convert("L")
    # Upscale small images so the center crop never fails below the crop size.
    if pil_img.width < size or pil_img.height < size:
        scale = size / min(pil_img.width, pil_img.height)
        new_w = max(int(pil_img.width * scale), size)
        new_h = max(int(pil_img.height * scale), size)
        pil_img = pil_img.resize((new_w, new_h), Image.LANCZOS)
    arr = np.asarray(pil_img, dtype=np.float64) / 255.0
    return _center_crop(arr, size)


def extract_noise_residual(image: np.ndarray) -> np.ndarray:
    if image.ndim == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    img = image.astype(np.float64)
    if img.max() > 1.0:
        img = img / 255.0

    img_uint8 = np.clip(img * 255.0, 0, 255).astype(np.uint8)
    try:
        denoised_uint8 = cv2.fastNlMeansDenoising(img_uint8, None, h=3, templateWindowSize=7, searchWindowSize=21)
    except cv2.error:
        denoised_uint8 = cv2.GaussianBlur(img_uint8, (3, 3), 0.8)
    denoised = denoised_uint8.astype(np.float64) / 255.0

    residual = img - denoised

    # Zero-mean rows and columns to suppress periodic scene content
    residual -= residual.mean(axis=1, keepdims=True)
    residual -= residual.mean(axis=0, keepdims=True)

    return residual


def estimate_fingerprint(residuals: list[np.ndarray]) -> np.ndarray:
    stack = np.stack(residuals, axis=0)
    fingerprint = stack.mean(axis=0)
    fingerprint -= fingerprint.mean()
    norm = np.linalg.norm(fingerprint)
    if norm > 0:
        fingerprint /= norm
    return fingerprint


def match(residual: np.ndarray, fingerprint: np.ndarray) -> dict:
    # Circular cross-correlation via FFT:
    #   C = IFFT( FFT(residual) * conj(FFT(fingerprint)) )
    F_residual = np.fft.fft2(residual)
    F_fingerprint = np.fft.fft2(fingerprint)
    cross = np.real(np.fft.ifft2(F_residual * np.conj(F_fingerprint)))

    peak_val = cross.max()
    peak_loc = np.unravel_index(np.argmax(cross), cross.shape)

    # NCC: peak normalized by L2 norms of both signals
    norm_r = np.linalg.norm(residual)
    norm_f = np.linalg.norm(fingerprint)
    denom = norm_r * norm_f
    ncc = float(peak_val / denom) if denom > 0 else 0.0

    # PCE: peak^2 / mean energy excluding a window around the peak
    h, w = cross.shape
    half = PEAK_EXCLUSION_WINDOW // 2
    mask = np.ones((h, w), dtype=bool)
    py, px = peak_loc
    for dy in range(-half, half + 1):
        for dx in range(-half, half + 1):
            mask[(py + dy) % h, (px + dx) % w] = False
    background = cross[mask]
    mean_energy = np.mean(background ** 2)
    pce = float(peak_val ** 2 / mean_energy) if mean_energy > 0 else 0.0

    same_device = ncc >= NCC_THRESHOLD or pce >= PCE_THRESHOLD

    return {"ncc": ncc, "pce": pce, "same_device": same_device}


def safe_device_id(device_id: str) -> str:
    sanitized = DEVICE_ID_PATTERN.sub("", device_id)
    return sanitized[:MAX_DEVICE_ID_LEN]
