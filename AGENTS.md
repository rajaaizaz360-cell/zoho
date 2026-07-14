# AGENTS.md

## Cursor Cloud specific instructions

### Repository layout (non-obvious)
- The `main` branch is a placeholder: it contains only `README.md` (the single word `zoho`). There is **no application, dependency manifest, build, test, or lint config on `main`**.
- The only real project currently lives on the feature branch `cursor/mirror-booth-print-ready-5454`, under `photo-booth-marketing/`. If you need to work on that code, check out that branch (or use `git worktree`) — it will not be present on `main`.

### What the project is
- `photo-booth-marketing/` is a **one-shot Python batch script**, not a long-running service. There is no web server, API, database, queue, or port to expose. "Running" it just processes images and exits.
- Entry point: `python3 photo-booth-marketing/enhance_print_ready.py`. It upscales/denoises/color-corrects photos and writes 300-DPI print-ready JPEG+PNG plus a `manifest.json`.

### Dependencies
- Python 3 (system `python3`, currently 3.12) with `opencv-python-headless`, `numpy`, and `Pillow`. There is **no `requirements.txt`/`pyproject.toml`**; the update script installs these directly.
- Use the **headless** OpenCV build (`opencv-python-headless`); the script does image processing only (no GUI), and the headless wheel avoids missing system GL libraries.
- This is Ubuntu 24.04 with an externally-managed system Python, so `pip3 install` needs `--break-system-packages` (already handled by the update script).

### Running / testing caveats
- `enhance_print_ready.py` has **hardcoded paths**: it reads input PNGs from `/tmp/booth-upscaled`, and writes to `/workspace/photo-booth-marketing/print-ready/` plus `/opt/cursor/artifacts/mirror-booth-print-ready/` and `/opt/cursor/artifacts/mirror-booth-previews/`.
- If `/tmp/booth-upscaled` is empty/missing, the script runs but produces no output (it globs `*.png` there). To exercise it end-to-end, populate `/tmp/booth-upscaled` with input images first (the real inputs are the 4× Real-ESRGAN upscales; the `photo-booth-marketing/originals/*.jpeg` can be used as stand-in inputs since `cv2.imread` reads by content, not extension).
- There are **no automated tests and no lint config** in the repo; verification is by running the script and inspecting the generated print-ready images / `manifest.json`.
