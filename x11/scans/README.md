# Scans

The sources for Fixed HD, kept here so that the font can be rebuilt from them.

| File | What it is | Used for |
|---|---|---|
| `6x13-ISO8859-1-Fixed.ttf` | X11's Fixed 6x13 (public domain), the ISO 8859-1 font with its line-drawing glyphs at 0x00–0x1F, converted to TrueType as a square of outline a pixel (100 units), from [bitmap-upscaling](https://github.com/e-n-f/bitmap-upscaling) (branch `upscaling-experiments`, `font-specimens/phase-grid/square-ls2-x11/ttf/`) | The bitmap: the space's width, the ascender and descender, the line-drawing glyphs, and the check of every outline against its pixels (`classic-mac/tools/bitmap.py`'s `outline_strike()`, `specimen/compare-fixed.png`) |
| `fixed-glyphs.json` | Where each character is on the sheet: its cell, origin and the bitmap's advance, in the coordinates of the 6-times sheet. From bitmap-upscaling's `font-specimens/phase-grid/pruna-picks-x11/X11_6x13_sq_ls2_6x_glyphs.json` | Cutting out and placing every character |
| `fixed-upscaled.png` | The sheet of Fixed's characters, upscaled to 48 times the bitmap's pixels (4032 × 14016): bitmap-upscaling's 6-times sheet, upscaled 8 times again by an AI upscaler on Replicate. Kept as 8-bit grey (the upscaler's output was a JPEG, its three channels equal) | The outlines |
| `fixed-upscaled-2.png` | A second upscaling of the same 6-times sheet, likewise (4032 × 14016) | The outlines of `V v m`, which it drew better (`RETRACE` in `classic-mac/tools/build.py`) |
