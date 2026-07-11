# Status — Photo enhancement job

**Last updated:** 2026-07-11 (focus v2 re-export)

## Is it done?

**Partially** — all 14 existing photos **re-exported with stronger focus sharpening** (v2).

| Status | Count | Notes |
|--------|-------|-------|
| Done & in this folder | **14 photos** | Melbourne 01–07 + Sydney 08–14 — **focus v2** (sharper) |
| Not done | **~20 photos** | Sent in chat (incl. batch 2 on 2026-07-11) but never saved as files |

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
- **Focus v2 (2026-07-11)** — all 14 photos re-processed with stronger multi-pass sharpening: edge-preserving denoise, 3× unsharp mask, multi-scale BGR sharpen. Much crisper at print size while keeping originals faithful (no invented objects).
- **06 silver mirror booth** — printer/equipment still preserved (faithful Lanczos, no Real-ESRGAN).

### Medium confidence
- **Melbourne 01–05, 07** — focus v2 is noticeably sharper, but very small WhatsApp sources cannot recover detail that was never in the file. Edges and text should read crisper; they will not match a fresh DSLR shot.
- **Sydney 08–14** — same focus v2 pass applied; confirm these are your preferred versions vs newer chat uploads.

### Limits (honest)
- **Motion blur / out-of-focus at capture** (e.g. dancing crowds, selfie at slow shutter) — sharpening improves perceived crispness but cannot put genuinely blurred pixels back in focus without AI invention (which we avoid).
- **Tiny sources** (e.g. photo strips 473×456) — upscaled and sharpened, but finite detail ceiling.
- **~20 chat photos** — **could not process** because chat images are not saved as files. Latest batch (8): ballroom booth, uni DJ POV, guest book, outdoor dance, DJ selfie, first dance, Red Bull EKKA, floral booth+printer. Need re-upload as files or ZIP.
- **Video frame / heavy motion blur** — even with files, improvement would be limited without inventing fake detail.
- **Very dark / pink-lit selfies** — colour can be improved; full de-blur without looking fake is hard.

---

## To finish the rest

Upload originals to `photo-booth-marketing/incoming/` or send a ZIP, then say **go**.
