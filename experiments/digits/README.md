# Experiments: generated figures

## Hit Parade

[Hit Parade](https://github.com/e-n-f/hit-parade), the revival of a face once common on sheet-music song titles,
has no known figures. `gen_hitparade.py` assembles a set from the font's own letters, so that the figures carry
its contrast (stems about 105 units, hairlines about 52), its curves and its terminals:

| Figure | Made from |
|---|---|
| 0 | the O, narrowed |
| 1 | the I, its top left serif replaced by a tapering flag |
| 2 | the hook of the ?, a tapering diagonal, and the Z's base |
| 3 | the B without its stem, the middle bar shortened |
| 4 | the I's foot on a stem, a thin diagonal and a thin bar |
| 5 | the E's top arm with its serif, a stem, and the lower half of the S |
| 6 | the upper half of the C over a narrowed o |
| 7 | the Z without its base, the diagonal carried on to the baseline along its slope |
| 8 | two narrowed o's, each cut away where it crosses the other's counter |
| 9 | the 6 turned round |

- **Narrowing keeps the weights.** A part is scaled across by f and then thickened sideways only, by
  stem·(1 − f)/2: a Minkowski sum with a horizontal segment. Stems come back to full weight while the
  hairlines stay thin. A plain outline offset would thicken the hairlines as well.
- **Free choices:** the figures are lining, at the cap height (700), and all on one width of 600, as metal type's
  figures were. Old-style figures could be made the same way from the lower case.
- **Weak spots:** the 5's stem and top bar are plain rectangles, and the 2's diagonal and the join of the 6's arc
  to its loop are stiffer than the face's own curves.

```bash
python3 experiments/digits/gen_hitparade.py <path to hit-parade>/hit-parade.ttf
```

It needs `fonttools` and `shapely`, and uses `../lowercase/glyphpoly.py`.
