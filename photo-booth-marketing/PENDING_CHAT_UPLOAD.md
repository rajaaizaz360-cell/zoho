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
| 15 | `15-ballroom-white-booth-chandelier.jpg` | Ballroom DJ stage — white backlit booth panels, chandelier, wooden dance floor |
| 16 | `16-uni-dj-pov-melbourne-rmit.jpg` | DJ POV over dance floor — Melbourne Uni / RMIT Cheer & Dance logos |
| 17 | `17-guestbook-pooja-sreeram.jpg` | Guest book — Pooja & Sreeram strip, djband.com.au branding |
| 18 | `18-outdoor-dance-floor-girls.jpg` | Outdoor portable dance floor — girls dancing barefoot, golden hour |
| 19 | `19-dj-pink-selfie.jpg` | DJ pink/magenta selfie — laptop with DJ software, crowd behind |
| 20 | `20-first-dance-dry-ice-fog.jpg` | Wedding first dance — dry ice fog, purple lighting |
| 21 | `21-red-bull-ekka-dj.jpg` | Red Bull / EKKA RACES outdoor DJ stage |
| 22 | `22-booth-printer-floral-backdrop.jpg` | Photo booth setup — floral backdrop, printer on table, beauty dish |

### Earlier batches (also NOT on disk)

| ID | Suggested filename | Description |
|----|-------------------|-------------|
| A | `a-mt-buller-dj-bongos.jpg` | Mt Buller outdoor DJ + bongos |
| B | `b-mirror-love-you-brett.jpg` | Gold mirror booth — “Love you Brett” |
| C | `c-mt-buller-dj-mic.jpg` | Mt Buller outdoor DJ + microphone |
| D | `d-dancing-queen-booth-group.jpg` | Black flight-case booth — “Dancing Queen?” group |
| E | `e-dj-pov-denon-macbook.jpg` | DJ POV — Denon + MacBook dance floor |
| F | `f-overhead-tufted-backdrop.jpg` | Overhead photobooth — white tufted backdrop |
| P | `p-night-dj-gold-balloons.jpg` | Night DJ + gold balloons |
| Q | `q-outdoor-wedding-night-selfie.jpg` | Outdoor wedding night selfie |
| R | `r-ballroom-tufted-beige-printer.jpg` | Ballroom wide — tufted backdrop + beige printer |
| S | `s-wedding-head-table.jpg` | Wedding head table — couple + child |
| T | `t-queenies-21st-strip.jpg` | Queenie’s 21st photo strip layout |

Once uploaded, run:
```bash
python3 photo-booth-marketing/enhance_print_ready.py process \
  --source photo-booth-marketing/incoming \
  --out photo-booth-marketing/print-ready/batch-03 \
  --reports photo-booth-marketing/analysis/batch-03
```
