# Mirror Photo Booth — Print-Ready Marketing Photos

Enhanced versions of the Melbourne Interactive Entertainment mirror photobooth marketing gallery (from [djbandmelbourne.com.au/mirror-photobooth](https://djbandmelbourne.com.au/mirror-photobooth/)).

## What changed

Each photo was processed **separately** for print:

1. **4× AI upscale** — Real-ESRGAN `realesrgan-x4plus` (detail recovery / deblur)
2. **Denoise** — mild NL-means to reduce WhatsApp/JPEG grain
3. **Color & contrast** — white balance + CLAHE + vibrance for a premium look
4. **Focus recovery** — dual-pass unsharp mask
5. **Print metadata** — 300 DPI tagged JPEG (q95, 4:4:4) and PNG

## Deliverables

| # | File | Print size @ 300 DPI |
|---|------|----------------------|
| 01 | `01-gold-frame-touch-to-start-print.jpg` | ~10.2 × 13.7 in |
| 02 | `02-purple-vip-red-carpet-print.jpg` | ~10.2 × 12.0 in |
| 03 | `03-wedding-sophia-brenden-print.jpg` | ~9.0 × 12.0 in |
| 04 | `04-gold-frame-outdoor-vip-print.jpg` | ~9.6 × 12.0 in |
| 05 | `05-gold-frame-last-chance-hot-print.jpg` | ~10.8 × 12.0 in |
| 06 | `06-silver-frame-smile-to-start-print.jpg` | ~12.0 × 11.3 in |
| 07 | `07-gold-frame-geometric-backdrop-print.jpg` | ~8.0 × 12.0 in |

- **JPEG** — best for web / most print labs  
- **PNG** — lossless master for further editing  
- **Originals** — in `originals/` for reference  

Re-run enhancement: `python3 photo-booth-marketing/enhance_print_ready.py` (expects upscaled PNGs in `/tmp/booth-upscaled`).
