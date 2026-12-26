# X11

A high-resolution recreation of the X Window System's bitmap font Fixed (6x13), drawn on the bitmap's own
metrics, as [`classic-mac/`](../classic-mac/)'s recreations of the early Macintosh's fonts are, and by the same
tools: set at 13 px, every character advances by exactly the bitmap's 6 pixels, so text set in it lines up as
the bitmap set it.

| Font | Recreates | Version | Files |
|---|---|---|---|
| Fixed HD | Fixed 6x13 (X Window System, public domain) | 1.005 | `fonts/otf/FixedHD-Regular.otf`, `fonts/ttf/FixedHD-Regular.ttf` |

Each font is in `fonts/otf/` (cubic outlines, unhinted) and `fonts/ttf/` (quadratic, hinted with
[ttfautohint](https://freetype.org/ttfautohint/) at 8–50 px).

<!-- downloads -->
## Download

**Fixed HD**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/x11/fonts/otf/FixedHD-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/x11/fonts/ttf/FixedHD-Regular.ttf)  
![Fixed HD](specimen/fonts/FixedHD-Regular.png)

<!-- /downloads -->

## Size and metrics

One bitmap pixel is 50 font units, and the em is X11's pixel size, 13 px, 650 units: set at 13 px, Fixed HD is
the bitmap's size. Its ascender is 11 px (550 units) and its descender 2 (100), so that lines are 13 px apart, as
the bitmap's are; the line gap is none. It is monospaced, and marked so: every character advances 6 pixels, 300
units.

As in `classic-mac/`, each character is traced at its 50 % contour from an AI upscaling of the bitmap, and its
strokes thickened by as much as gives the font the bitmap's ink, over A–Z, a–z and 0–9: by 2 units a side, to
98.5 %. [`specimen/line-fixed.png`](specimen/line-fixed.png) sets the alphabets and figures on one line in the
bitmap and in Fixed HD, and [`specimen/compare-fixed.png`](specimen/compare-fixed.png) sets every character over
its bitmap (pink), with its advance underlined.

The box-drawing characters (`┘ ┐ ┌ └ ┼ ├ ┤ ┴ ┬ │`), the scan lines (`⎺ ⎻ ─ ⎼ ⎽`) and the shaded block (`▒`) are
drawn otherwise: made of the bitmap's own pixels, square, so that they meet their neighbours' to make lines and
fills. The upscaling drew `u ù ú ü` a little taller than the x-height the other letters keep to (the bitmap's,
6 px), and their bodies are shortened to it. The dots of `. : ;`, crosses of five pixels in the bitmap, are as the upscaling drew them: crosses with
curved sides.

## Character set

Fixed HD has ISO 8859-1 (ASCII and Latin-1) and, where X11's Fixed has it at the control codes 0x01–0x1F, the
VT100's line-drawing set, at its Unicode places: `◆ ▒ ␉ ␌ ␍ ␊ ° ± ␤ ┘ ┐ ┌ └ ┼ ⎺ ⎻ ─ ⎼ ⎽ ├ ┤ ┴ ┬ │ ≤ ≥ π ≠ £ ·`.
(`° ± £ ·` are only there: the font's Latin-1 places for them share those glyphs.) Its `␋` (0x0A) isn't on the
upscaled sheet, so isn't here, and its 0x00, a dotted box, is X11's sign of a character the font hasn't, so isn't
kept.

## How the font is made

The sources are in `scans/`, and [`scans/README.md`](scans/README.md) says where each came from. The tools are
`classic-mac/`'s, with Fixed's settings in `tools/fixed.py`; they need what `classic-mac/` needs
(`classic-mac/requirements.txt`).

```bash
python3 x11/tools/build.py       # x11/fonts/otf, x11/fonts/ttf
python3 x11/tools/specimen.py    # x11/specimen/, and Fixed HD's ink against the bitmap's
python3 scripts/font_links.py    # the download lists and their specimen lines
```

