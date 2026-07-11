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

## Still waiting for file upload (~15 unique chat photos)

| ID | Description |
|----|-------------|
| A | Mt Buller outdoor DJ + bongos |
| B | Gold mirror booth — “Love you Brett” |
| C | Mt Buller outdoor DJ + microphone |
| D | Black flight-case booth — “Dancing Queen?” group |
| E | DJ POV — Denon + MacBook dance floor |
| F | Overhead photobooth — white tufted backdrop |
| G | Outdoor dance floor — girls dancing (photo) |
| H | Ballroom — white backlit booth + chandelier |
| I | Uni DJ POV — Melbourne/RMIT logos |
| J | Guest book — Pooja & Sreeram strip |
| K | Outdoor dance — video frame (limited improvement) |
| L | DJ pink selfie |
| M | First dance + dry ice fog |
| N | Red Bull / EKKA RACES outdoor DJ |
| O | Booth setup — printer + floral backdrop (table) |
| P | Night DJ + gold balloons |
| Q | Outdoor wedding night selfie |
| R | Ballroom wide — tufted backdrop + beige printer |
| S | Wedding head table — couple + child |
| T | Queenie’s 21st photo strip layout |

Once uploaded, run:
```bash
python3 photo-booth-marketing/enhance_print_ready.py process \
  --source photo-booth-marketing/incoming \
  --out photo-booth-marketing/print-ready/batch-03 \
  --reports photo-booth-marketing/analysis/batch-03
```
