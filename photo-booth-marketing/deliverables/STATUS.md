# Status — Photo enhancement job

**Last updated:** 2026-07-11 (Real-ESRGAN zero-blur re-export)

## Is it done?

**Partially** — all 14 existing photos **re-exported with Real-ESRGAN AI upscale** for maximum sharpness.

| Status | Count | Notes |
|--------|-------|-------|
| Done & in this folder | **14 photos** | Melbourne 01–07 + Sydney 08–14 — **Real-ESRGAN + edge polish** |
| Not done | **~20 photos** | Sent in chat but never saved as files |

---

## What's in this folder

```
deliverables/
├── originals/          ← source files used
├── print-ready-jpg/    ← use these for print / web (300 DPI)
├── print-ready-png/    ← lossless masters
├── analysis/           ← per-photo tailored fix report (JSON)
├── manifest.json       ← full index
├── PENDING_CHAT_UPLOAD.md
└── STATUS.md           ← this file
```

**Download everything:**  
https://github.com/rajaaizaz360-cell/zoho/tree/cursor/mirror-booth-print-ready-5454/photo-booth-marketing/deliverables

**ZIP:**  
https://github.com/rajaaizaz360-cell/zoho/archive/refs/heads/cursor/mirror-booth-print-ready-5454.zip  
(then open `photo-booth-marketing/deliverables/`)

---

## Confidence notes (honest)

### High confidence
- **Real-ESRGAN re-export (2026-07-11)** — AI upscale recovers detail that faithful Lanczos + sharpening cannot. Text (“Touch Here to Start”, “SMILE TO START”), gold/silver frames, and booth edges are now crisp and print-ready.
- **Edge-masked polish** — light post-sharpen on edges only (no grain explosion on flat areas).

### Please verify
- **06 silver mirror booth** — Real-ESRGAN was used (you previously flagged printer changes). Check the printer beside the booth matches your original. Reply if you want photo 06 re-done faithful-only.

### Limits
- **Motion blur at capture** (dancing crowds, moving subjects) — AI can improve but cannot fully fix out-of-focus motion.
- **~20 chat photos** — still need file/ZIP upload to process.

---

## To finish the rest

Upload originals to `photo-booth-marketing/incoming/` or send a ZIP, then say **go**.
