# Metal Time

Digital fonts traced from the **foundry metal type** of Stanley Morison's Times, as cast in Germany by
Johannes Wagner of Ingolstadt (from 1961) and shown on its specimen cards (*Schriftmuster-Karteikarten*),
photographed by the [Letterform Archive](https://www.flickr.com/photos/letterformarchive/).
Wagner cut it "after the original drawings of the Monotype Corporation" (Monotype series 327, and 334 for the bold).
Like most hand-set and hot-metal Times, it has **short descenders**: p and q reach only 150 units below the
baseline, against about 215 in digital Times New Roman, whose descenders were lengthened for phototype and
digital use. The rest of its proportions are close to the digital font's: cap height 662 and
x-height 458 units (Times New Roman: 662 and 447).

| Font | Source card | Files |
|---|---|---|
| Metal Time Regular | *Times normal*, Jowa 73 | `fonts/otf/MetalTime-Regular.otf`, `fonts/ttf/MetalTime-Regular.ttf` |
| Metal Time Italic | *Times kursiv*, Jowa 75 | `fonts/otf/MetalTime-Italic.otf`, `fonts/ttf/MetalTime-Italic.ttf` |
| Metal Time Bold | *Times halbfett*, Jowa 74 | `fonts/otf/MetalTime-Bold.otf`, `fonts/ttf/MetalTime-Bold.ttf` |

There is no Bold Italic, because neither foundry's cards show one: each lists only *normal*, *kursiv* and
*halbfett* among its *weitere Garnituren*.

The `.otf` files have the fitted cubic Béziers and are unhinted. The `.ttf` files are converted to quadratics with
integer coordinates and hinted with [ttfautohint](https://freetype.org/ttfautohint/), as in
[Metal Pal](../metal-pal/). The fonts have 1000 units per em, with the cap height at 662, as in digital Times New
Roman, so the two can be set at the same size.

<!-- downloads -->
## Download

**Metal Time Regular**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/metal-time/fonts/otf/MetalTime-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/metal-time/fonts/ttf/MetalTime-Regular.ttf)  
![Metal Time Regular](specimen/fonts/MetalTime-Regular.png)

**Metal Time Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/metal-time/fonts/otf/MetalTime-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/metal-time/fonts/ttf/MetalTime-Italic.ttf)  
![Metal Time Italic](specimen/fonts/MetalTime-Italic.png)

**Metal Time Bold**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/metal-time/fonts/otf/MetalTime-Bold.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/metal-time/fonts/ttf/MetalTime-Bold.ttf)  
![Metal Time Bold](specimen/fonts/MetalTime-Bold.png)

<!-- /downloads -->

## Two foundries' Times

The Bauersche Giesserei of Frankfurt also cast Times, from 1964 ("after designs by Stanley Morison"), and its cards
of *Times Antiqua*, *Times Kursiv* and *Times Antiqua halbfett* (BG 121–123) are in the same collection. The two
cuttings are the same design. Overlaid at the same cap height (`tools/compare_bg.py`), nearly every letter, figure
and capital of each style differs by little more than the two printings do (5–14% of the ink not in common; more
for a few thin italic letters, i l H, where a shift of a few units counts for much, but whose shapes and slant
are the same), and the two foundries' x-heights and descenders agree within 1–2%. A few letters were drawn
differently:

- Roman: Bauer's **f** has a smaller hook and a shorter crossbar; its **g** is narrower, with a deeper lower bowl;
  its **j** has a shorter tail that hardly turns back under the line.
- Italic: Bauer's **f** has shorter tails above and below, and its **j** a differently drawn tail.
- Bold: none.

So the fonts are traced from Wagner's cards, which show more characters (ffi, ffl, ( [ § * † —), and Bauer's
forms of those letters are alternates in stylistic set 1 (`ss01`), with the fi fl ff ligatures made with its f
(Bauer had no ffi or ffl; with `ss01` they are its ff followed by i or l). The characters that only Bauer's
cards show (the German quotation marks „ ”, the middle dot ·, and the bold's ! and ?) come from them too.
Each Bauer card is scaled by its own cap height, and its ink thinned by the 0.5–1 unit by which it printed
heavier than Wagner's.

The cards also differ in how the figures were cast. Wagner's figures are proportional (*Zifferndicke:
Bildweite*), as in the fonts. Bauer cast its 6–12 p figures on an en (*Halbgeviert*), which the `tnum` feature
gives: figures on a 500-unit body.

## Character set and features

Each style has every character on Wagner's card: a–z, A–Z, ä ö ü Ä Ö Ü ß, the figures,
`& . , : ; - ’ ( [ ! ? § * † — «` (no ! or ? in the Bold, whose card doesn't show them), and the accented
letters on the card's *Akzente* line: á à â é è ê ë í ì î ï ó ò ô ú ù û ç æ œ É È Ê Ë Ç Æ Œ. With Bauer's
„ ” · (and the Bold's ! ?), the rest are put together from parts of the cards:

- Á À Â Í Ì Î Ï Ó Ò Ô Ú Ù Û Ý Ÿ ý ÿ ı: the cards' own accents on their own letters
- ) ]: ( and [ turned. ‘ “: ’ and ” turned, as in Times. ‚: ’ on the baseline of „. `'` `"`: ’ and ”
- »: « turned. ‹ ›: one chevron of « ». – (en dash): the em dash with its middle removed

The fonts have no ñ, å, ø, /, = or other characters that don't appear on the cards.

| Feature | What it does |
|---|---|
| default figures | lining figures, proportionally spaced (Wagner's *Bildweite*) |
| `tnum` | the figures on an en (500-unit) body |
| `liga` | fi fl ff ffi ffl |
| `ss01` (Regular, Italic) | Bauer's f, g and j (Regular) or f and j (Italic), and its fi fl ff |
| `salt` (Regular, Italic) | the same alternates, letter by letter |

There is no kerning, because metal type had none. Sorts were cast with their side bearings, and the kerned sorts
(f, j and the italic's long-tailed letters) overhang their bodies here as they did in metal.

## How the fonts are made

The method is [Metal Pal](../metal-pal/)'s, and so are most of the tools. Everything is under `tools/` and runs
from this directory (`metal-time/`); the scans are in `scans/`, and [`scans/README.md`](scans/README.md) says
where each came from.

1. **Segmentation and rasters** (`tools/sheets.py`, `tools/extract.py`). Each line of a card's type list is split
   into connected components, grouped where they overlap horizontally. `sheets.py` maps the groups to glyph
   names; where the italic i and j overlap, it picks out each letter's components. A line through the letters'
   bottoms gives each line's baseline. The median height of H I E F L T Z makes the cap height 662 units (about
   2.2 units per pixel on Wagner's cards). The *Akzente* line is a smaller size; it is scaled to the main size's
   x-height and thinned to its stems (4–5 units). `python3 tools/extract.py contact` draws the numbered groups.
2. **Tracing** (`common/trace.py`): the 50% ink iso-line, smoothed between corners and fitted with lines and cubic
   Béziers within 2.5 units.
3. **Spacing** (`tools/spacing.py`). Two sorts set side by side leave a gap between their inks of exactly the
   right side bearing of the first plus the left side bearing of the second. The pairs come from the type list's
   runs and from the eight display lines (12–48 p) on each card's other side, matched letter by letter to their
   text and scaled to font units by their letters' widths. Least squares solves for all side bearings at once,
   with a tracking term for each display line and for the type list's capitals (Wagner letterspaced them by
   33–75 units). Each display line's word spaces are also equations: in a line of metal type every word space
   is the same width, and that ties the side bearings of capitals that begin words to those of lower-case
   letters. Weak priors make symmetric letters equal-sided and pull every bearing towards a typical value.
   Residuals are 5–8 units. The type list sets the ligatures and ß apart from the other letters, so they take
   the left side of their f and the right side of their last letter (ß: of the b).
4. **Assembly** (`tools/build.py`): Bauer's characters and alternates, the accented letters and derived glyphs,
   the OpenType features, the OTF and TTF files, and hinting.

The specimens' labels need the DejaVu fonts (`fonts-dejavu` on Debian and Ubuntu) at
`/usr/share/fonts/truetype/dejavu/`.

```
pip install -r requirements.txt
python3 tools/extract.py      # build/raster-<Style>.pkl, build/raster-BG-<Style>.pkl
python3 tools/spacing.py      # build/spacing-<Style>.json
python3 tools/compare_bg.py   # (optional) build/compare-bg-<Style>.png: how Bauer's letters differ from Wagner's
python3 tools/build.py        # fonts/otf, fonts/ttf (a few minutes)
python3 tools/specimen.py     # specimen/
python3 ../scripts/font_links.py   # the download lists and their specimen lines
```

Each font's version is in `VERSIONS` in `tools/build.py`. Raise it whenever that font changes, as
[CONTRIBUTING.md](../CONTRIBUTING.md) requires; `scripts/check_font_versions.py` at the repository root checks it.

### Checking against the scans

[`specimen/compare-Regular.png`](specimen/compare-Regular.png), [`-Italic`](specimen/compare-Italic.png) and
[`-Bold`](specimen/compare-Bold.png) show each card's type list above the same letters set in the font at the same
cap height. [`specimen/display-Regular.png`](specimen/display-Regular.png),
[`-Italic`](specimen/display-Italic.png) and [`-Bold`](specimen/display-Bold.png) show each display line of the
card's other side above the same text in the font, set as long: the letters and their spacing line up, and only
the word spaces differ, because the card's lines are justified.

## Limitations

- The outlines are the type as printed on the specimen cards, with its ink spread. Nothing is "corrected"
  towards the drawings.
- Each style comes from one size, its card's type list. The text sizes (6–11 p) were cut for their sizes and are
  not traced.
- The accents, æ œ Æ Œ, and the quotation marks and middle dot from Bauer's cards, come from smaller sizes or
  another printing, and are scaled.
- The italic capitals' spacing is the least certain. Several of them (T, F, P, W) overhang the lower case in the
  display lines, as kerned sorts, and a single side bearing can't also fit them next to other capitals in the
  type list; those pairs are left out, and a few capitals' sides rest partly on the priors.

The fonts are called *Metal Time* because *Times* and *Times New Roman* are trademarks of Monotype. The names
appear here only to identify the historical type the fonts are traced from. This project is not affiliated
with the trademark owner.
