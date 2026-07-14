# Pending chat photos — need file upload

The photos you sent in chat were **visible to the agent but not saved as files** on the server.  
To process the remaining batch with **originality-first** enhancement, please upload them as files:

## Option A (best)
Drag files into `photo-booth-marketing/incoming/` in the repo, or attach them in chat **with filenames** (e.g. `15-booth-printer-florals.jpg`).

## Option B
Upload a single ZIP to chat containing all originals.

---

## Already processed (14 photos)

### Melbourne mirror booth (7)
`print-ready/melbourne/01` … `07`

### Sydney photobooth (7)
`print-ready/sydney/08` … `14`

---

## Still waiting for file upload (~20 unique chat photos)

Chat images are **visible to the agent but not saved as files** — re-upload required.

### Batch 2 received in chat (2026-07-11) — 8 photos, NOT on disk yet

| # | Suggested filename | Description |
|---|-------------------|-------------|
| 15 | `15-ballroom-white-booth-chandelier.jpg` | Ballroom DJ stage — white backlit booth panels, chandelier |
| 16 | `16-uni-dj-pov-melbourne-rmit.jpg` | DJ POV — Melbourne Uni / RMIT Cheer & Dance logos |
| 17 | `17-guestbook-pooja-sreeram.jpg` | Guest book — Pooja & Sreeram, djband.com.au |
| 18 | `18-outdoor-dance-floor-girls.jpg` | Outdoor dance floor — girls dancing barefoot |
| 19 | `19-dj-pink-selfie.jpg` | DJ pink/magenta selfie with laptop |
| 20 | `20-first-dance-dry-ice-fog.jpg` | Wedding first dance — dry ice fog |
| 21 | `21-red-bull-ekka-dj.jpg` | Red Bull / EKKA RACES outdoor DJ |
| 22 | `22-booth-printer-floral-backdrop.jpg` | Booth + printer + floral backdrop |

### Earlier batches (also NOT on disk)

See `photo-booth-marketing/PENDING_CHAT_UPLOAD.md` for full list (A–T).

Once uploaded, run:
```bash
python3 photo-booth-marketing/enhance_print_ready.py process \
  --source photo-booth-marketing/incoming \
  --out photo-booth-marketing/print-ready/batch-03 \
  --reports photo-booth-marketing/analysis/batch-03
```
