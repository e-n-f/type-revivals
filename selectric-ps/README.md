# Selectric PS

Digital fonts traced from IBM's **proportional-spacing** single-element type: the elements of the Mag Card
Executive, the Electronic Typewriter 50 and the Selectric System/2000 typewriters (1970s–80s), which give each
character a whole number of 1/60-inch units: 3 for an i, 5 for an a, 6 for an n, 7 for an m or a capital H.
The fonts keep those widths exactly, so text set in them falls where the machine would have put it.

| Font | Slant | Word space | Sources |
|---|---|---|---|
| Selectric PS Arcadia | | 5 units | Electronic 50 page; System/2000 catalogue |
| Selectric PS Boldface | | 4 units | Electronic 50 page; System/2000 catalogue |
| Selectric PS Boldface Italic | 9° | 5 units | Electronic 50 page; System/2000 catalogue |
| Selectric PS Essay | | 4 units (set, not measured) | System/2000 catalogue |
| Selectric PS Essay Italic | 12.5° | 4 units | Electronic 50 page (Latin American keyboard); System/2000 catalogue |
| Selectric PS Modern | | 4 units | Electronic 50 page; System/2000 catalogue (Modern and Modern Accounting) |
| Selectric PS Thesis | | 4 units | Electronic 50 page; System/2000 catalogue |
| Selectric PS Title | | 4 units | Electronic 50 page; System/2000 catalogue |

Arcadia, Boldface, Boldface Italic and Modern share their names, and their drawings, with the Executive's
[Arcadia, Bold Face 1, Bold Face 1 Italic and Modern](../executive/), but they are not the same fonts. Each was
redrawn at a new size (Boldface at 91 % of Bold Face 1; Arcadia at about 103 %, with wider capitals; Modern
lighter, with a smaller x-height against its capitals) and refitted to a new table of widths in 1/60 inch,
which separates letters the Executive lumped together: f and t from i, n from a.

The sources:

- **The Electronic 50 page**: IBM, "IBM type styles: single element / print wheel" (about 1980), page 7,
  "Proportional spacing type styles": in each face a paragraph, the two alphabets and two lines of signs,
  typed on the Electronic Typewriter 50 and printed at its size (1193 dpi as scanned).
- **The System/2000 catalogue**: IBM, "IBM Typewriter Catalog: IBM Selectric System/2000 Typewriters",
  pages 24, 26, 28 and 30: each face's alphabets with the signs of the top row (1200 dpi).

<!-- downloads -->
## Download

**Selectric PS Arcadia**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSArcadia-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSArcadia-Regular.ttf)  
![Selectric PS Arcadia](specimen/fonts/SelectricPSArcadia-Regular.png)

**Selectric PS Boldface**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSBoldface-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSBoldface-Regular.ttf)  
![Selectric PS Boldface](specimen/fonts/SelectricPSBoldface-Regular.png)

**Selectric PS Boldface Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSBoldfaceItalic-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSBoldfaceItalic-Italic.ttf)  
![Selectric PS Boldface Italic](specimen/fonts/SelectricPSBoldfaceItalic-Italic.png)

**Selectric PS Essay**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSEssay-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSEssay-Regular.ttf)  
![Selectric PS Essay](specimen/fonts/SelectricPSEssay-Regular.png)

**Selectric PS Essay Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSEssayItalic-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSEssayItalic-Italic.ttf)  
![Selectric PS Essay Italic](specimen/fonts/SelectricPSEssayItalic-Italic.png)

**Selectric PS Modern**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSModern-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSModern-Regular.ttf)  
![Selectric PS Modern](specimen/fonts/SelectricPSModern-Regular.png)

**Selectric PS Thesis**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSThesis-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSThesis-Regular.ttf)  
![Selectric PS Thesis](specimen/fonts/SelectricPSThesis-Regular.png)

**Selectric PS Title**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/otf/SelectricPSTitle-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/selectric-ps/fonts/ttf/SelectricPSTitle-Regular.ttf)  
![Selectric PS Title](specimen/fonts/SelectricPSTitle-Regular.png)

<!-- /downloads -->

## Size and spacing

The fonts have 100 font units to the 1/60-inch unit, so 6000 to the inch: at 1000 units to the em, **set at
12 pt they print at the typewriter's own size**. The line spacing is single spacing, six lines to the inch
(1000 units). Each advance is its whole number of units, and each character keeps the place in its cell that
the scans show, but for the parentheses and brackets, which are centred in theirs. They are seen only in the
lines of signs, always in the same order, where the scan fixes where their ink falls but not where their cells
begin: the fit put both parentheses about 3/4 unit right of centre in every face, and both brackets about as
far left, off balance around a word (`CENTRE` in `tools/build.py`). The fonts are at version 1.002.

Every face has the same widths. Fitted face by face, the seven faces on the Electronic 50's page come out
with the same table, to within a stray unit on a character seen in only one or two places; the machine
evidently knows one table for all its proportional elements. The fonts take the table fitted to all the faces
together:

| Units | Characters |
|---|---|
| 3 | `! i j l` |
| 4 | `' ( ) , : ; I [ ] f t` |
| 5 | `" # $ % & * - . / ? J a c e o r s z ¢ ± ¼ ½ ¿` and the figures |
| 6 | `+ = @ E F L P S Z b d g h k n p q u v x y ° Ñ ñ` |
| 7 | `A B C D G H K M N O Q R T U V W X Y _ m w` |

The figures are given one width (5), as a typewriter's are for setting tables; fitted separately, every one but
the 1 comes out at 5.0 ± 0.2, and the 1 at 4.4. Some signs, seen only in their lines of signs, fit between
two widths and are rounded: `& ' + _ ° ± Ñ` (5.5–5.7, 3.5, 5.7, 6.6, 5.6, 5.5, 5.5 units).

The word space is measured from the paragraph's gaps between words: 4 units in most faces, but 5 in Arcadia
and Boldface Italic, whose first lines run 8 units longer than the others' over their 8 word spaces. (The
machine may have let the typist set it.) Essay, with no paragraph, takes 4.

## Character set

The 90 characters the sources show of the elements' US keyboard: the alphabets, the figures and
`! " # $ % & ' ( ) * + , - . / : ; = ? @ [ ] _ ¢ ° ± ¼ ½`. Essay Italic's page shows its Latin American
element, with `Ñ ñ ¿` in place of `@ ¢ ±`: the font has all of them, its `@ ¢ ±` from the catalogue's US
element, and its `_`, which printed on neither, Essay's. Essay, only in the catalogue, has
the alphabets, the figures and `! # $ % & ( ) * + - = @ _ ¢ ° ±`.

## How the fonts are made

```
python3 tools/read.py        # build/occ-<Face>.pkl, build/widths.json: every print, and the widths
python3 tools/build.py       # fonts/otf/*.otf, fonts/ttf/*.ttf
python3 tools/specimen.py    # specimen/compare-<Face>.png, specimen/specimen.png
```

1. **Reading** (`read.py`). Each line's ink is cut into groups: a character's pieces (an i's dot, a %'s
   circles) put together where they overlap across, after an italic's slant is taken out (the shear that makes
   the line's column profile sharpest). On the Electronic 50's page a word's groups are its letters, counted.
2. **Widths.** Within a word, the distance between two neighbours' centres is half the sum of their widths
   plus the difference of their offsets in their cells. All the pairs of all the faces give a least-squares fit
   of one table of widths and each face's offsets. A run seen only in one order (an alphabet, a line of signs)
   fixes only the sums of neighbours' widths, which could alternate up and down along it; each character's ink
   width plus a margin is a weak guess at its width that stops this. The page's scale is the one that puts
   the widths of the characters seen most nearest whole units: 19.89 px to the unit, 0.7 % off its scanned
   dpi.
3. **The catalogue's lines**, with the widths known, are read by counting where every character printed, or
   else by matching each group to the cell it falls in, the line's scale (about 20.2 px to the unit) and origin
   searched for; a line one group short (a character that didn't print) leaves out the character that best
   fits the gaps. Their pairs join the fit.
4. **Baselines**: a line at the scan's tilt (measured on its long lines; the pages are turned by up to a
   quarter of a degree) through the feet of the flat-footed characters.
5. **Glyphs** (`build.py`). Every print is set to the stroke thickness of the page's letters (at the level of
   its ink that gives that thickness; a sign at its line's letters' median level), placed in font units by
   its cell and baseline, and the prints of a character aligned and averaged (the median, with three or
   more). The catalogue's prints sit a little differently in their cells and print lighter and a little
   smaller than the page's, so they are used only for characters the page doesn't show. The average is traced
   (`common/trace.py`).
6. **Levelling** (`common/level.py`). Most characters are averaged from only a few prints, each a few units high or
   low on its line, and set together they made a wavy line. Each letter and figure is moved up or down: one with a
   flat foot onto the line of the face's flat feet; any other by the mean of its bottom's and top's distances from
   the median of its class (round bottoms, pointed bottoms, capitals' tops, x-height, ascenders, figures). In a
   face with old-style figures (its 3 5 7 9 hanging below the line) those figures are measured against one another.
   An edge more than 40 units from its class's line is taken for the design's, not the print's (the 9 of Selectric
   PS Modern and Executive Modern, which hangs below their other figures), and isn't followed; where the bottom and
   top disagree by more than 25 units, the bottom is followed. A V, W, v or w follows its flat top serifs rather
   than its thin, smudged point, unless that would leave the point floating above the others'. An N, whose corners
   can be points past the line above and below (Executive Modern's), is centred between its ends.

`specimen/compare-<Face>.png` sets each of the page's lines in the font under the scan, from the same left
edge: the lines run to the same length.

## Not yet done

- **Document**, the Mag Card Executive's Document element, is in no source here but the Mag Card brochure's
  coarse page (about 145 dpi). D. Stempel AG's foundry "IBM-dokument" (1960) is the same drawing, but it is the
  Executive's Documentary, on the Executive's widths: its text fits the Executive's table in 1/32 inch to
  0.07–0.09 unit, and this table to only 0.45 unit. It is the source of [Executive Documentary](../executive/).
- The catalogue's other proportional elements' accounting and ASCII variants differ only in their signs.
