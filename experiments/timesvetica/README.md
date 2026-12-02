# Timesvetica (experiment)

Times and Helvetica blended halfway by the method of the New York 12 Blend
([`classic-mac/tools/sdfblend.py`](../../classic-mac/tools/sdfblend.py)): the two glyphs are put on the same guide
lines (descender, baseline, x-height, cap height, ascender, each the average of the two fonts') and centred on
the average of their ink boxes, the second is registered onto the first by a thin-plate spline through their
matched ink edges, both are warped halfway to each other's shape, and their signed distance fields averaged.
Each pair is first lined up by its own guide lines (a capital's baseline and cap height, a figure's baseline
and figure height, a lower-case letter's descender, baseline, x-height and ascender, a sign's own ink box) and, where both have as many upright stems, by
its stems (`7` and `g` as the first version: centred on their ink boxes, by all five guide lines at once, by
their edges, which they came out better by); `V v z` and the figures but `1` and `7` are registered by their centerlines, whose hairlines the edges can't pair with thick
strokes; `W` and `w` are two of the blended `V` and `v`, each narrowed, its arms thickened back to the `V`'s
thickness across the stroke. Advances are the average of the two.

![Specimen](specimen.png)

The fonts are URW's Nimbus Roman and Nimbus Sans (metric clones of Times and Helvetica, from urw-base35), read
from the system and not kept here; no font is made, only the specimen.

```bash
python3 experiments/timesvetica/blend.py [A.otf B.otf]
```

Where the two designs share a letter's structure, the blend is a plausible semi-serif: Times's proportions and
contrast halfway to Helvetica's, its serifs halved. Where they don't, it isn't: Times's two-storey `g` against
Helvetica's single-storey one, the two fonts' `Q` tails and `@`. Blending such a pair needs a choice of one
design or the other, as the New York blend makes for its `§` and `™`.

`python3 experiments/timesvetica/blend.py --sheet` also writes [`sheet.png`](sheet.png), every ASCII character
blended, on a grid at 1000 px to the em (15600 × 12000), to be cleaned up by hand, with faint grey lines for each
glyph's baseline, x-height, cap height and advance; and `sheet.json`, each glyph's origin on it (px, y down) and
its advance (em units).

[`sheet-edited.png`](sheet-edited.png) is the sheet with glyphs cleaned up by hand (so far A J M Q R T V e f k q z
1 3 5 % & *; `7` and `g` are the blend's, as the first version made them): the edits, from a JPEG, where they differ from the sheet by more than 24 levels of grey, and the
sheet's own pixels everywhere else, so that only the edits carry the JPEG's noise; [`specimen-edited.png`](specimen-edited.png) sets text from it:

```bash
python3 experiments/timesvetica/blend.py --from=experiments/timesvetica/sheet-edited.png
```

![Specimen, edited](specimen-edited.png)
