# Scans

The fonts are traced from the PCS MUNIX manuals scanned by the Internet Archive (600 dpi), which the harvest
downloads page by page (see the main README). This directory keeps only the smaller images the build also uses:

| File | What | Used for |
|---|---|---|
| `wp-table1-roman.png`, `-italic.png`, `-bold.png` | troff's Table I (font style examples) as reprinted in the book *Word Processing on the UNIX System*, photographed | the weight calibration, and roman and italic glyphs with too few samples in the manuals (its bold is overprinted roman, never used) |
| `wp-table1-special.png` | the same table's special font | the special font (`tools/special.py`) |
| `munix-2a-0267-fonts.png` | MUNIX Programmer's Manual vol. 2A, p. 267 (the troff tutorial's font lines), cropped and with the paper evened out | the comparison in `specimen/compare-munix.png` |
| `v5-bold/*.jpg` | bold text cropped from the Fifth Edition Unix manual | the bold lower case (and a few figures) |
| `v5-italic/*.jpg` | italic text cropped from the Fifth Edition Unix manual | italic samples |
| `bsd42-bold/*.jpg` | bold text cropped from the 4.2BSD Programmer's Supplementary Documents | bold samples, above all the capitals and figures |
| `v5-bold-dollar/*` | two bold dollar signs from the Fifth Edition manual | the bold $ |
