#!/usr/bin/env python3
"""Enhance upscaled mirror booth marketing photos for print-ready delivery."""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

UPSCALED = Path("/tmp/booth-upscaled")
OUT_DIR = Path("/workspace/photo-booth-marketing/print-ready")
ARTIFACTS = Path("/opt/cursor/artifacts/mirror-booth-print-ready")
PREVIEWS = Path("/opt/cursor/artifacts/mirror-booth-previews")

# Target ~300 DPI for common print sizes:
# A4 portrait ~2480x3508, A3 ~3508x4961, 8x10 ~2400x3000
# We keep native 4x upscale when already large enough, else ensure min long edge.
MIN_LONG_EDGE = 3600
JPEG_QUALITY = 95


def unsharp_mask(img: Image.Image, radius: float = 1.6, percent: int = 140, threshold: int = 2) -> Image.Image:
    return img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))


def denoise_light(bgr: np.ndarray) -> np.ndarray:
    # Mild denoise to reduce WhatsApp compression grain without smearing detail
    return cv2.fastNlMeansDenoisingColored(bgr, None, 3, 3, 7, 21)


def dehaze_contrast(bgr: np.ndarray, clip: float = 1.8) -> np.ndarray:
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8))
    l2 = clahe.apply(l)
    return cv2.cvtColor(cv2.merge([l2, a, b]), cv2.COLOR_LAB2BGR)


def auto_white_balance(bgr: np.ndarray, strength: float = 0.35) -> np.ndarray:
    result = bgr.astype(np.float32)
    avg = result.reshape(-1, 3).mean(axis=0)
    gray = avg.mean()
    scale = gray / (avg + 1e-6)
    scale = 1.0 + (scale - 1.0) * strength
    balanced = result * scale
    return np.clip(balanced, 0, 255).astype(np.uint8)


def ensure_min_size(img: Image.Image, min_long: int = MIN_LONG_EDGE) -> Image.Image:
    w, h = img.size
    long_edge = max(w, h)
    if long_edge >= min_long:
        return img
    scale = min_long / long_edge
    nw, nh = int(round(w * scale)), int(round(h * scale))
    return img.resize((nw, nh), Image.Resampling.LANCZOS)


def polish(path: Path) -> dict:
    bgr = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError(f"Failed to read {path}")

    bgr = denoise_light(bgr)
    bgr = auto_white_balance(bgr, strength=0.28)
    bgr = dehaze_contrast(bgr, clip=1.6)

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb)

    # Mild clarity / presence
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.12)
    img = ImageEnhance.Brightness(img).enhance(1.03)
    img = unsharp_mask(img, radius=1.4, percent=155, threshold=2)
    img = unsharp_mask(img, radius=0.6, percent=90, threshold=1)

    img = ensure_min_size(img)

    stem = path.stem
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    PREVIEWS.mkdir(parents=True, exist_ok=True)

    jpg_path = OUT_DIR / f"{stem}-print.jpg"
    png_path = OUT_DIR / f"{stem}-print.png"
    art_jpg = ARTIFACTS / f"{stem}-print.jpg"
    preview = PREVIEWS / f"{stem}-preview.jpg"

    # Embed 300 DPI for print workflows
    img.save(jpg_path, "JPEG", quality=JPEG_QUALITY, optimize=True, dpi=(300, 300), subsampling=0)
    img.save(png_path, "PNG", dpi=(300, 300))
    img.save(art_jpg, "JPEG", quality=JPEG_QUALITY, optimize=True, dpi=(300, 300), subsampling=0)

    preview_img = img.copy()
    preview_img.thumbnail((1200, 1600), Image.Resampling.LANCZOS)
    preview_img.save(preview, "JPEG", quality=88, optimize=True)

    w, h = img.size
    return {
        "name": stem,
        "width": w,
        "height": h,
        "megapixels": round(w * h / 1_000_000, 2),
        "jpg": str(jpg_path),
        "png": str(png_path),
        "artifact": str(art_jpg),
        "preview": str(preview),
        "print_at_300dpi_inches": [round(w / 300, 2), round(h / 300, 2)],
    }


def main() -> None:
    results = []
    for path in sorted(UPSCALED.glob("*.png")):
        print(f"Enhancing {path.name}...")
        meta = polish(path)
        print(
            f"  -> {meta['width']}x{meta['height']} "
            f"({meta['megapixels']} MP) ~{meta['print_at_300dpi_inches'][0]}x{meta['print_at_300dpi_inches'][1]} in @300dpi"
        )
        results.append(meta)

    summary = {
        "count": len(results),
        "photos": results,
        "notes": [
            "4x Real-ESRGAN (realesrgan-x4plus) upscale",
            "Denoise + CLAHE contrast + white balance",
            "Dual-pass unsharp mask for focus recovery",
            "Saved JPEG (q95, 4:4:4) and PNG at 300 DPI metadata",
        ],
    }
    summary_path = OUT_DIR / "manifest.json"
    summary_path.write_text(json.dumps(summary, indent=2))
    (ARTIFACTS / "manifest.json").write_text(json.dumps(summary, indent=2))
    print(f"Wrote {summary_path}")


if __name__ == "__main__":
    main()
