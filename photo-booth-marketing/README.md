# DJ Band / Photo Booth — Print-Ready Marketing Photos

## Download (one folder)

**All finished work is in:** [`deliverables/`](deliverables/)

- `deliverables/print-ready-jpg/` — 14 print-ready JPEGs @ 300 DPI  
- `deliverables/print-ready-png/` — lossless PNG masters  
- `deliverables/originals/` — source files  
- `deliverables/analysis/` — per-photo reports  
- `deliverables/STATUS.md` — what's done / not done / confidence notes  

GitHub: https://github.com/rajaaizaz360-cell/zoho/tree/cursor/mirror-booth-print-ready-5454/photo-booth-marketing/deliverables

ZIP: https://github.com/rajaaizaz360-cell/zoho/archive/refs/heads/cursor/mirror-booth-print-ready-5454.zip

---

## Ongoing workflow (per photo)

**Hard rule: originality first.** Never invent, replace, or redesign objects (printers, props, people, branding, on-screen text). Quality fixes only.

1. Inspect each photo separately
2. Write a tailored fix plan
3. Confirm when requested
4. Process with faithful Lanczos upscale + tailored polish
5. Export separate JPEG + PNG @ 300 DPI

## Processed batches

| Batch | Folder | Count |
|-------|--------|-------|
| Melbourne mirror booth | `print-ready/melbourne/` | 7 |
| Sydney photobooth | `print-ready/sydney/` | 7 |

Combined manifest: `print-ready/manifest.json`  
Per-photo analysis: `analysis/melbourne/`, `analysis/sydney/`

## Commands

```bash
# Full pipeline for a folder of originals
python3 photo-booth-marketing/enhance_print_ready.py process \
  --source photo-booth-marketing/incoming \
  --out photo-booth-marketing/print-ready/batch-03 \
  --reports photo-booth-marketing/analysis/batch-03

# Plan only (no export)
python3 photo-booth-marketing/enhance_print_ready.py plan \
  --source photo-booth-marketing/incoming
```

## Chat uploads

Photos sent in chat are **not always saved as files**. For large batches, upload files to `incoming/` or send a ZIP. See `PENDING_CHAT_UPLOAD.md`.

## Download

- Folder: https://github.com/rajaaizaz360-cell/zoho/tree/cursor/mirror-booth-print-ready-5454/photo-booth-marketing/print-ready
- ZIP: https://github.com/rajaaizaz360-cell/zoho/archive/refs/heads/cursor/mirror-booth-print-ready-5454.zip
