# Experiments: generated lower cases

Prototypes, not revivals. Two faces in this repository have no lower case of their own: their lower-case keys
type small capitals. These scripts draw a *plausible* lower case for each from what the capitals and small
capitals determine. A third script does the same for Highway Gothic Series D, whose lower case is itself a
modern derivation, to compare against it. Nothing here is traced from a source, and nothing here is part of the released fonts.

| Script | Font | From |
|---|---|---|
| `gen_orator.py` | `OratorLowerProto.ttf` | `selectric/fonts/ttf/SelectricOrator-Regular.ttf` |
| `gen_copperplate.py` | `CopperplateLowerProto.ttf` | `executive/fonts/ttf/ExecutiveCopperplateGothic1-Regular.ttf` |
| `gen_highway.py <font>` | `HighwayDLowerProto.ttf` | `ttf/Highway61Revisited-D.ttf` from [e-n-f/highway-61-revisited](https://github.com/e-n-f/highway-61-revisited) |

They need Python 3 with `fonttools` and `shapely`, and run from anywhere:

```bash
python3 experiments/lowercase/gen_orator.py
python3 experiments/lowercase/gen_copperplate.py
python3 experiments/lowercase/gen_highway.py <path to highway-61-revisited>/ttf/Highway61Revisited-D.ttf
python3 experiments/lowercase/show.py <font> "line|line" out.png [size]   # a quick specimen
```

## Method

- **Kept as they are:** c o s v w x z. The small capitals already are these letters.
- **Drawn:** the rest, as stroked skeletons at the small capitals' stroke weight, on the face's own
  heights: x-height = the small capitals' height, ascenders = the cap height. They reuse the face's parts
  where it has them: bowls shaped like its O (superellipses), n's arch, and u as n turned round. b/d and
  p/q are mirror pairs.
- **Free choices,** which the capitals cannot settle: the a and g (two-storey a, one-storey g in both),
  descender length, and the shapes of f, t, j, r, y.

## Orator

Drawn on Orator's 600-unit cell, with round stroke ends and Orator's I serifs on i, j and l. Descenders are
210 units: the line is only 1000.

IBM did make a lower case for Orator, which made a check possible. **Orator L/A** ("Language Arts") and
**Presentor** are both in *IBM Type Styles: Single Element/Print Wheel* (1981,
[archive.org ibm-type-styles-single-element-print-wheel](https://archive.org/details/ibm-type-styles-single-element-print-wheel),
page 3). The generated letters were drawn first; then they were compared with that page
(`orator-compare-1981.png`). The comparison showed four faults in the drawing, which were fixed: r's arm
was too short, f had a foot bar, y's tail was bent, and the descenders were too long.

What still differs is a free choice: IBM used a **single-storey a** in both faces (it suits language-arts
teaching), and here it is two-storey. IBM's i and l seem to lack the foot bar. IBM's letters also print
lighter, and the generated strokes are smooth where the capitals keep the scans' ink wobble.

## Copperplate Gothic

Drawn for Executive Copperplate Gothic 1, whose small capitals are 57 % of its cap height. Copperplate 2's are
78 %, too tall to serve as an x-height. Widths are the Executive's units of 1/36 inch: 2 units (356) for
i j l f t r, 3 (533) for most letters, 4 (711) for m. The strokes end in the face's flares (its tiny serifs,
rounded by the typewriter's ink). A straight stroke that ends steeply is carried to the baseline, x-height,
ascender or descender and cut level, as the capitals' diagonals are.

Copperplate Gothic never had a lower case, so there is nothing to check this against. It is only plausible.

## Highway Gothic Series D

Series D has a lower case in practice, but its oldest attested form is a modern addition: the 1966 *Standard
Alphabets* drew a lower case only for Series E(M). Highway 61 Revisited derives D's from E(M)'s by the rule the
1961 capitals follow from series to series. `gen_highway.py` instead draws one from D's capitals alone, ignoring
E(M), to compare the two kinds of guess. It takes the font's x-height (525), ascenders at the cap height and
230-unit descenders, so the comparison is of forms rather than proportions.

Series D has no small capitals, so they are made by the rule that keeps the stroke. Each capital is scaled
uniformly by s = (x-height − stroke)/(cap height − stroke) = 0.716 and then offset outward by stroke·(1 − s)/2.
The result sits exactly on the baseline and x-height with the capitals' 107.81-unit stroke. c o s v w x z are
these small capitals; k takes the small K's arms on an ascender stem; b d p q g take the small o as their bowl.
The rest are flat-ended stroked skeletons.

`highway-d-compare.png` sets it under Highway 61 Revisited's D and FHWA's 2000 D (from that repository's
`specimen/specimen-lc-versions.png`). The proportions, weight, structure and line length come out close to both.
What the capitals could not supply, and E(M) did, is the lower case's own detail:

- the slanted cuts on the ascenders of b d h k l and the descenders of p q;
- the terminals of a c e s t f j r, cut at angles where these are cut square across the stroke;
- the thinning where an arch leaves its stem in n m h r u, and the shape of the g's hook.

These are what make the lower case look like Highway Gothic rather than like a sans with Highway Gothic's
capitals, and they are exactly what a sibling face supplies and an extrapolation from the capitals cannot.
