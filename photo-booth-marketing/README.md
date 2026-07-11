# Mirror Photo Booth — Print-Ready Marketing Photos

## Ongoing workflow (per photo)

For every new batch, each photo is handled **individually** — not with one shared preset.

**Hard rule: originality first.** Never invent, replace, or redesign objects (printers, props, people, branding, on-screen text). Quality fixes only.

1. **Inspect** the photo visually and with metrics (blur, noise, exposure, resolution, color cast)
2. **Write a tailored plan** for that photo only (what to fix + why)
3. **Confirm** the per-image plan before processing (when you ask)
4. **Upscale + enhance** using that photo’s recipe (default: faithful Lanczos — no content invention)
5. **Export** separate print-ready JPEG + PNG @ 300 DPI

### Typical per-image decisions
| Finding | Treatment |
|---------|-----------|
| Soft / blurry | Stronger dual-pass sharpen |
| Heavy WhatsApp/JPEG grain | Stronger denoise |
| Already sharp & clean | Light polish only |
| Tiny source | 4× faithful Lanczos upscale |
| Larger source | 2× faithful Lanczos upscale |
| Warm/cool cast | Stronger white-balance |
| Dark / crushed shadows | Lift + local contrast |
| Blown highlights | Pull brightness, gentler contrast |

### Commands
```bash
# 1) Drop new originals into incoming/
mkdir -p photo-booth-marketing/incoming

# 2) Analyse each photo and print a tailored plan
python3 photo-booth-marketing/enhance_print_ready.py plan \
  --source photo-booth-marketing/incoming

# 3) After AI upscale into /tmp/booth-upscaled, apply tailored recipes
python3 photo-booth-marketing/enhance_print_ready.py enhance
```

Analysis reports land in `photo-booth-marketing/analysis/`.

---

## Batch 1 deliverables (already processed)

Enhanced Melbourne Interactive Entertainment mirror photobooth gallery photos.

| # | File | Print size @ 300 DPI |
|---|------|----------------------|
| 01 | `01-gold-frame-touch-to-start-print.jpg` | ~10.2 × 13.7 in |
| 02 | `02-purple-vip-red-carpet-print.jpg` | ~10.2 × 12.0 in |
| 03 | `03-wedding-sophia-brenden-print.jpg` | ~9.0 × 12.0 in |
| 04 | `04-gold-frame-outdoor-vip-print.jpg` | ~9.6 × 12.0 in |
| 05 | `05-gold-frame-last-chance-hot-print.jpg` | ~10.8 × 12.0 in |
| 06 | `06-silver-frame-smile-to-start-print.jpg` | ~12.0 × 11.3 in |
| 07 | `07-gold-frame-geometric-backdrop-print.jpg` | ~8.0 × 12.0 in |

- **JPEG** — web / most print labs  
- **PNG** — lossless master  
- **Originals** — `originals/`
