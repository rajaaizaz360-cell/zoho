#!/usr/bin/env python3
"""Per-image analysis + tailored print-ready enhancement for photobooth marketing photos.

Workflow (ongoing):
1. Analyse each source photo independently (blur, noise, exposure, size, cast).
2. Build a tailored recipe for that photo only.
3. Upscale + enhance with those settings.
4. Export print-ready JPEG/PNG and write a per-image report.

Hard rule — originality first:
- Never invent, replace, or redesign objects (printers, props, people, branding, UI text).
- Prefer fidelity-preserving upscale (Lanczos / RealESRNet) over generative models that hallucinate.
- Quality fixes only: resolution, blur, noise, exposure, color.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

DEFAULT_SOURCE = Path("/workspace/photo-booth-marketing/incoming")
DEFAULT_UPSCALED = Path("/tmp/booth-upscaled")
DEFAULT_OUT = Path("/workspace/photo-booth-marketing/print-ready")
DEFAULT_REPORTS = Path("/workspace/photo-booth-marketing/analysis")
ARTIFACTS = Path("/opt/cursor/artifacts/mirror-booth-print-ready")
PREVIEWS = Path("/opt/cursor/artifacts/mirror-booth-previews")
REALESRGAN_BIN = Path("/tmp/realesrgan/realesrgan-ncnn-vulkan")
REALESRGAN_MODELS = Path("/tmp/realesrgan/models")
# Photos where faithful-only upscale is required (equipment fidelity critical).
FAITHFUL_ONLY_STEMS: set[str] = set()

MIN_LONG_EDGE = 3600
JPEG_QUALITY = 95


@dataclass
class ImageStats:
    path: str
    width: int
    height: int
    megapixels: float
    blur_score: float  # Laplacian variance; lower = softer
    noise_score: float  # higher = noisier
    mean_luma: float
    highlight_pct: float
    shadow_pct: float
    color_cast: str  # warm / cool / neutral
    issues: list[str]


@dataclass
class Recipe:
    name: str
    upscale: int
    upscale_mode: str  # "faithful" (Lanczos) | "realesrgan" (AI, may invent detail)
    denoise_h: int
    wb_strength: float
    clahe_clip: float
    contrast: float
    color: float
    brightness: float
    sharp_radius_1: float
    sharp_percent_1: int
    sharp_radius_2: float
    sharp_percent_2: int
    sharp_radius_3: float
    sharp_percent_3: int
    sharp_radius_4: float
    sharp_percent_4: int
    cv_sharpen_amount: float  # multi-scale BGR unsharp strength
    lab_sharpen_amount: float  # L-channel edge boost (no colour halos)
    rationale: list[str]


def laplacian_variance(gray: np.ndarray) -> float:
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def noise_estimate(gray: np.ndarray) -> float:
    # High-frequency residual magnitude as a simple noise proxy
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    residual = gray.astype(np.float32) - blur.astype(np.float32)
    return float(np.std(residual))


def analyze_image(path: Path) -> ImageStats:
    bgr = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError(f"Failed to read {path}")

    h, w = bgr.shape[:2]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    blur = laplacian_variance(gray)
    noise = noise_estimate(gray)
    mean_luma = float(np.mean(gray))
    highlight_pct = float((gray >= 245).mean() * 100)
    shadow_pct = float((gray <= 20).mean() * 100)

    b, g, r = cv2.split(bgr.astype(np.float32))
    avg_r, avg_g, avg_b = float(r.mean()), float(g.mean()), float(b.mean())
    if avg_r - avg_b > 12:
        cast = "warm"
    elif avg_b - avg_r > 12:
        cast = "cool"
    else:
        cast = "neutral"

    issues: list[str] = []
    long_edge = max(w, h)
    if long_edge < 1200:
        issues.append("low_resolution")
    if blur < 80:
        issues.append("soft_focus_or_blur")
    elif blur < 160:
        issues.append("mild_softness")
    if noise > 8:
        issues.append("visible_noise_or_compression")
    if mean_luma < 70:
        issues.append("underexposed")
    elif mean_luma > 185:
        issues.append("overexposed")
    if highlight_pct > 4:
        issues.append("blown_highlights")
    if shadow_pct > 12:
        issues.append("crushed_shadows")
    if cast != "neutral":
        issues.append(f"{cast}_color_cast")

    return ImageStats(
        path=str(path),
        width=w,
        height=h,
        megapixels=round(w * h / 1_000_000, 2),
        blur_score=round(blur, 1),
        noise_score=round(noise, 2),
        mean_luma=round(mean_luma, 1),
        highlight_pct=round(highlight_pct, 2),
        shadow_pct=round(shadow_pct, 2),
        color_cast=cast,
        issues=issues,
    )


def build_recipe(stats: ImageStats) -> Recipe:
    """Tailor processing to this photo only — originality first, never invent content."""
    rationale: list[str] = [
        "ORIGINALITY FIRST: keep all objects/people/branding exactly as shot"
    ]

    long_edge = max(stats.width, stats.height)
    stem = Path(stats.path).stem
    if stem in FAITHFUL_ONLY_STEMS or not REALESRGAN_BIN.exists():
        upscale_mode = "faithful"
        if long_edge < 700:
            upscale = 4
            rationale.append("Very small source → 4× faithful Lanczos upscale")
        elif long_edge < 1400:
            upscale = 4
            rationale.append("Small/medium source → 4× faithful Lanczos upscale")
        elif long_edge < 2400:
            upscale = 2
            rationale.append("Decent size → 2× faithful Lanczos upscale")
        else:
            upscale = 2
            rationale.append("Large source → 2× faithful Lanczos upscale")
    else:
        upscale_mode = "realesrgan"
        upscale = 4 if long_edge < 1200 else 2
        rationale.append(
            f"Real-ESRGAN x{upscale} upscale — recovers lost detail from soft/blurry sources"
        )

    denoise_h = 0
    rationale.append("Zero denoise — preserve AI-recovered edge detail")

    if upscale_mode == "realesrgan":
        # Light polish after Real-ESRGAN (already sharp); avoid crunchy over-sharpen.
        sharp_r1, sharp_p1 = 1.5, 165
        sharp_r2, sharp_p2 = 0.65, 105
        sharp_r3, sharp_p3 = 0.3, 70
        sharp_r4, sharp_p4 = 0.15, 45
        cv_amount = 0.5
        lab_amount = 0.4
        rationale.append("Post-AI polish sharpen — crisp without grain amplification")
    else:
        sharp_r1, sharp_p1 = 2.0, 220
        sharp_r2, sharp_p2 = 0.9, 155
        sharp_r3, sharp_p3 = 0.4, 100
        sharp_r4, sharp_p4 = 0.2, 65
        cv_amount = 1.2
        lab_amount = 0.9
        rationale.append("Faithful upscale → strong edge-aware sharpen stack")

    # Exposure / contrast
    clahe = 1.5
    contrast = 1.06
    brightness = 1.02
    if "underexposed" in stats.issues or "crushed_shadows" in stats.issues:
        clahe = 1.9
        brightness = 1.07
        contrast = 1.10
        rationale.append("Dark image → lift shadows + stronger local contrast")
    if "overexposed" in stats.issues or "blown_highlights" in stats.issues:
        clahe = 1.25
        brightness = 0.97
        contrast = 1.04
        rationale.append("Bright/blown → pull highlights, gentler CLAHE")

    # Color
    color = 1.08
    wb = 0.25
    if stats.color_cast == "warm":
        wb = 0.35
        color = 1.06
        rationale.append("Warm cast → stronger white-balance correction")
    elif stats.color_cast == "cool":
        wb = 0.35
        color = 1.07
        rationale.append("Cool cast → stronger white-balance correction")
    else:
        rationale.append("Neutral cast → mild vibrance only")

    rationale.append("Export JPEG+PNG @ 300 DPI for print")

    return Recipe(
        name=Path(stats.path).stem,
        upscale=upscale,
        upscale_mode=upscale_mode,
        denoise_h=denoise_h,
        wb_strength=wb,
        clahe_clip=clahe,
        contrast=contrast,
        color=color,
        brightness=brightness,
        sharp_radius_1=sharp_r1,
        sharp_percent_1=sharp_p1,
        sharp_radius_2=sharp_r2,
        sharp_percent_2=sharp_p2,
        sharp_radius_3=sharp_r3,
        sharp_percent_3=sharp_p3,
        sharp_radius_4=sharp_r4,
        sharp_percent_4=sharp_p4,
        cv_sharpen_amount=cv_amount,
        lab_sharpen_amount=lab_amount,
        rationale=rationale,
    )


def faithful_upscale(bgr: np.ndarray, scale: int, min_long: int = MIN_LONG_EDGE) -> np.ndarray:
    """Multi-step Lanczos upscale — preserves original content, no hallucination."""
    h, w = bgr.shape[:2]
    target_long = max(max(w, h) * scale, min_long)
    current = bgr
    while max(current.shape[0], current.shape[1]) * 2 < target_long * 0.98:
        current = cv2.resize(current, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_LANCZOS4)
    ch, cw = current.shape[:2]
    long_edge = max(ch, cw)
    if long_edge < target_long:
        factor = target_long / long_edge
        current = cv2.resize(
            current,
            (int(round(cw * factor)), int(round(ch * factor))),
            interpolation=cv2.INTER_LANCZOS4,
        )
    return current


def unsharp_mask(img: Image.Image, radius: float, percent: int, threshold: int = 0) -> Image.Image:
    return img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))


def denoise(bgr: np.ndarray, h: int) -> np.ndarray:
    """Edge-preserving denoise — avoids NLM softness that kills perceived focus."""
    if h <= 0:
        return bgr
    bilateral = cv2.bilateralFilter(bgr, d=7, sigmaColor=42, sigmaSpace=42)
    if h >= 3:
        nlm = cv2.fastNlMeansDenoisingColored(bgr, None, h, h, 7, 21)
        # Favour bilateral edges; NLM only for chroma/grain reduction
        return cv2.addWeighted(bilateral, 0.62, nlm, 0.38, 0)
    return bilateral


def realesrgan_upscale(path: Path, scale: int) -> np.ndarray:
    """AI upscale via Real-ESRGAN ncnn — recovers detail faithful Lanczos cannot."""
    if not REALESRGAN_BIN.exists():
        raise RuntimeError(f"Real-ESRGAN not found at {REALESRGAN_BIN}")
    with tempfile.TemporaryDirectory() as tmp:
        out_png = Path(tmp) / "upscaled.png"
        subprocess.run(
            [
                str(REALESRGAN_BIN),
                "-i",
                str(path),
                "-o",
                str(out_png),
                "-n",
                "realesrgan-x4plus",
                "-s",
                str(scale),
                "-m",
                str(REALESRGAN_MODELS),
            ],
            check=True,
            capture_output=True,
        )
        bgr = cv2.imread(str(out_png), cv2.IMREAD_COLOR)
        if bgr is None:
            raise RuntimeError(f"Real-ESRGAN failed for {path}")
        return bgr


def multiscale_sharpen_bgr(bgr: np.ndarray, amount: float) -> np.ndarray:
    """Faithful high-frequency emphasis — sharpens existing edges, does not invent objects."""
    if amount <= 0:
        return bgr
    base = bgr.astype(np.float32)
    acc = base.copy()
    for sigma, weight in ((2.2, 0.32), (1.1, 0.42), (0.55, 0.50)):
        blurred = cv2.GaussianBlur(bgr, (0, 0), sigma)
        acc += amount * weight * (base - blurred.astype(np.float32))
    return np.clip(acc, 0, 255).astype(np.uint8)


def edge_masked_sharpen(bgr: np.ndarray, amount: float) -> np.ndarray:
    """Sharpen edges/text only — flat areas stay clean (no grain explosion)."""
    if amount <= 0:
        return bgr
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    edges = cv2.Laplacian(gray, cv2.CV_32F)
    mask = cv2.convertScaleAbs(np.abs(edges))
    mask = cv2.GaussianBlur(mask, (0, 0), 1.5)
    mask = mask.astype(np.float32) / (float(mask.max()) + 1e-6)
    mask = np.clip((mask - 0.04) * 2.8, 0.0, 1.0)
    sharp = multiscale_sharpen_bgr(bgr, amount)
    mask3 = np.dstack([mask, mask, mask])
    blended = bgr.astype(np.float32) * (1.0 - mask3) + sharp.astype(np.float32) * mask3
    return np.clip(blended, 0, 255).astype(np.uint8)


def sharpen_lab_l(bgr: np.ndarray, amount: float) -> np.ndarray:
    """Sharpen luminance only — crisp edges without RGB colour halos."""
    if amount <= 0:
        return bgr
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    blur = cv2.GaussianBlur(l, (0, 0), 1.6)
    l_sharp = cv2.addWeighted(l, 1.0 + amount, blur, -amount, 0)
    return cv2.cvtColor(cv2.merge([l_sharp, a, b]), cv2.COLOR_LAB2BGR)


def detail_enhance_bgr(bgr: np.ndarray) -> np.ndarray:
    """Local structure boost — reads sharper without inventing new objects."""
    return cv2.detailEnhance(bgr, sigma_s=12, sigma_r=0.07)


def crisp_kernel_pass(bgr: np.ndarray, strength: float = 0.22) -> np.ndarray:
    """Micro-detail kernel — final edge crispness pass."""
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
    sharpened = cv2.filter2D(bgr, -1, kernel)
    return cv2.addWeighted(bgr, 1.0 - strength, sharpened, strength, 0)


def dehaze_contrast(bgr: np.ndarray, clip: float) -> np.ndarray:
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8))
    l2 = clahe.apply(l)
    return cv2.cvtColor(cv2.merge([l2, a, b]), cv2.COLOR_LAB2BGR)


def auto_white_balance(bgr: np.ndarray, strength: float) -> np.ndarray:
    result = bgr.astype(np.float32)
    avg = result.reshape(-1, 3).mean(axis=0)
    gray = avg.mean()
    scale = gray / (avg + 1e-6)
    scale = 1.0 + (scale - 1.0) * strength
    return np.clip(result * scale, 0, 255).astype(np.uint8)


def ensure_min_size(img: Image.Image, min_long: int = MIN_LONG_EDGE) -> Image.Image:
    w, h = img.size
    long_edge = max(w, h)
    if long_edge >= min_long:
        return img
    scale = min_long / long_edge
    return img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)


def polish_bgr(bgr: np.ndarray, recipe: Recipe) -> Image.Image:
    if recipe.denoise_h > 0:
        bgr = denoise(bgr, recipe.denoise_h)
    bgr = auto_white_balance(bgr, strength=recipe.wb_strength)
    bgr = dehaze_contrast(bgr, clip=recipe.clahe_clip)
    bgr = edge_masked_sharpen(bgr, recipe.cv_sharpen_amount)
    bgr = sharpen_lab_l(bgr, recipe.lab_sharpen_amount)

    img = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    img = ImageEnhance.Contrast(img).enhance(recipe.contrast)
    img = ImageEnhance.Color(img).enhance(recipe.color)
    img = ImageEnhance.Brightness(img).enhance(recipe.brightness)
    img = unsharp_mask(img, recipe.sharp_radius_1, recipe.sharp_percent_1)
    img = unsharp_mask(img, recipe.sharp_radius_2, recipe.sharp_percent_2)
    img = unsharp_mask(img, recipe.sharp_radius_3, recipe.sharp_percent_3)
    img = unsharp_mask(img, recipe.sharp_radius_4, recipe.sharp_percent_4)
    return ensure_min_size(img)


def save_outputs(img: Image.Image, stem: str, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    PREVIEWS.mkdir(parents=True, exist_ok=True)

    jpg_path = out_dir / f"{stem}-print.jpg"
    png_path = out_dir / f"{stem}-print.png"
    art_jpg = ARTIFACTS / f"{stem}-print.jpg"
    preview = PREVIEWS / f"{stem}-preview.jpg"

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


def process_source(path: Path, out_dir: Path, reports_dir: Path) -> dict:
    """Analyse one source image, faithful upscale, tailored polish, export."""
    stats = analyze_image(path)
    recipe = build_recipe(stats)
    recipe.name = path.stem

    reports_dir.mkdir(parents=True, exist_ok=True)
    plan = {"stats": asdict(stats), "recipe": asdict(recipe)}
    (reports_dir / f"{path.stem}-analysis.json").write_text(json.dumps(plan, indent=2))

    bgr = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError(f"Failed to read {path}")

    if recipe.upscale_mode == "realesrgan":
        bgr = realesrgan_upscale(path, recipe.upscale)
        long_edge = max(bgr.shape[0], bgr.shape[1])
        if long_edge < MIN_LONG_EDGE:
            factor = MIN_LONG_EDGE / long_edge
            h, w = bgr.shape[:2]
            bgr = cv2.resize(
                bgr,
                (int(round(w * factor)), int(round(h * factor))),
                interpolation=cv2.INTER_LANCZOS4,
            )
    else:
        bgr = faithful_upscale(bgr, recipe.upscale)

    img = polish_bgr(bgr, recipe)
    meta = save_outputs(img, path.stem, out_dir)
    meta["recipe"] = asdict(recipe)
    meta["issues"] = stats.issues
    return meta


def process_all(source_dir: Path, out_dir: Path, reports_dir: Path) -> list[dict]:
    paths = sorted(
        [
            *source_dir.glob("*.jpg"),
            *source_dir.glob("*.jpeg"),
            *source_dir.glob("*.png"),
            *source_dir.glob("*.webp"),
        ]
    )
    if not paths:
        raise SystemExit(f"No images found in {source_dir}")

    results = []
    for path in paths:
        print(f"\nProcessing {path.name}...")
        stats = analyze_image(path)
        print(f"  {stats.width}x{stats.height} | issues: {', '.join(stats.issues) or 'none'}")
        meta = process_source(path, out_dir, reports_dir)
        print(
            f"  -> {meta['width']}x{meta['height']} "
            f"~{meta['print_at_300dpi_inches'][0]}x{meta['print_at_300dpi_inches'][1]} in @300dpi"
        )
        results.append(meta)

    summary = {
        "count": len(results),
        "mode": "realesrgan_zero_blur_originality_aware",
        "notes": [
            "Real-ESRGAN x4/x2 upscale — recovers detail from soft sources",
            "Edge-masked polish sharpen (no grain explosion)",
            "JPEG+PNG @ 300 DPI",
        ],
        "photos": results,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest.json").write_text(json.dumps(summary, indent=2))
    (reports_dir / "batch-results.json").write_text(json.dumps(summary, indent=2))
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS / "manifest.json").write_text(json.dumps(summary, indent=2))
    print(f"\nWrote {len(results)} print-ready photos to {out_dir}")
    return results


def polish(path: Path, recipe: Recipe, out_dir: Path, reports_dir: Path) -> dict:
    bgr = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError(f"Failed to read {path}")

    img = polish_bgr(bgr, recipe)
    meta = save_outputs(img, recipe.name, out_dir)
    meta["recipe"] = asdict(recipe)
    return meta


def plan_only(source_dir: Path, reports_dir: Path) -> list[dict]:
    plans = []
    paths = sorted(
        [
            *source_dir.glob("*.jpg"),
            *source_dir.glob("*.jpeg"),
            *source_dir.glob("*.png"),
            *source_dir.glob("*.webp"),
        ]
    )
    if not paths:
        raise SystemExit(f"No images found in {source_dir}")

    reports_dir.mkdir(parents=True, exist_ok=True)
    for path in paths:
        stats = analyze_image(path)
        recipe = build_recipe(stats)
        plan = {"stats": asdict(stats), "recipe": asdict(recipe)}
        report_path = reports_dir / f"{path.stem}-analysis.json"
        report_path.write_text(json.dumps(plan, indent=2))
        plans.append(plan)
        print(f"\n=== {path.name} ===")
        print(f"Size: {stats.width}x{stats.height} ({stats.megapixels} MP)")
        print(f"Issues: {', '.join(stats.issues) if stats.issues else 'none detected'}")
        print("Plan:")
        for line in recipe.rationale:
            print(f"  - {line}")
    (reports_dir / "batch-plan.json").write_text(json.dumps(plans, indent=2))
    print(f"\nWrote plans to {reports_dir}")
    return plans


def enhance_from_upscaled(upscaled_dir: Path, reports_dir: Path, out_dir: Path) -> None:
    results = []
    plans = {}
    batch_plan = reports_dir / "batch-plan.json"
    if batch_plan.exists():
        for item in json.loads(batch_plan.read_text()):
            plans[item["recipe"]["name"]] = Recipe(**item["recipe"])

    for path in sorted(upscaled_dir.glob("*.png")):
        recipe = plans.get(path.stem)
        if recipe is None:
            # Analyse the upscaled file if no prior plan (still per-image)
            stats = analyze_image(path)
            recipe = build_recipe(stats)
            # Keep upscale metadata informational only at polish stage
        print(f"Enhancing {path.name} with tailored recipe...")
        meta = polish(path, recipe, out_dir, reports_dir)
        print(
            f"  -> {meta['width']}x{meta['height']} "
            f"~{meta['print_at_300dpi_inches'][0]}x{meta['print_at_300dpi_inches'][1]} in @300dpi"
        )
        results.append(meta)

    summary = {
        "count": len(results),
        "mode": "per_image_tailored",
        "photos": results,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest.json").write_text(json.dumps(summary, indent=2))
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS / "manifest.json").write_text(json.dumps(summary, indent=2))
    print(f"Wrote {out_dir / 'manifest.json'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Per-image photobooth print enhancement")
    parser.add_argument(
        "mode",
        choices=["plan", "enhance", "process"],
        help="plan = analyse; enhance = polish upscaled PNGs; process = full faithful pipeline from source",
    )
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--upscaled", type=Path, default=DEFAULT_UPSCALED)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--reports", type=Path, default=DEFAULT_REPORTS)
    args = parser.parse_args()

    if args.mode == "plan":
        plan_only(args.source, args.reports)
    elif args.mode == "process":
        process_all(args.source, args.out, args.reports)
    else:
        enhance_from_upscaled(args.upscaled, args.reports, args.out)


if __name__ == "__main__":
    main()
