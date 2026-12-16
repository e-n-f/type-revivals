# Wide Time

A digital font traced from the **wide version of Times New Roman**, as printed in the running text of Stanley
Morison's *A Tally of Types*, whose entry on Times is set in it ("A wide version, more suited to longer lines, is
here before the reader's eye"). At the same cap height, its lowercase is about 5% wider than the foundry Times of
[Metal Time](../metal-time/) and its capitals 6% wider, on a smaller x-height (0.63 of the cap height against
Metal Time's 0.69) and with longer descenders (−209 units against −148).

| Font | Files |
|---|---|
| Wide Time Regular | `fonts/otf/WideTime-Regular.otf`, `fonts/ttf/WideTime-Regular.ttf` |

The `.otf` file has the fitted cubic Béziers and is unhinted. The `.ttf` file has quadratic outlines and is
hinted with [ttfautohint](https://freetype.org/ttfautohint/). The font has 1000 units per em and is scaled to
the cap height of Metal Time (its flat capitals about 662 units tall), so the two match at the same point size.

![The screenshot above the same lines set in Wide Time](specimen/compare.png)

*Above: page 4 of the screenshots. Below: the same lines set in Wide Time at the same size, without justification.*

<!-- downloads -->
## Download

**Wide Time Regular**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/wide-time/fonts/otf/WideTime-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/wide-time/fonts/ttf/WideTime-Regular.ttf)  
![Wide Time Regular](specimen/fonts/WideTime-Regular.png)

<!-- /downloads -->

## Sources

`scans/tally-1.png` … `tally-5.png`: five screenshots of photographs of the book's pages, about 100 px per line,
some 2,900 letters in all. The text is transcribed in `tools/text.py`, with its italic marked.

All five pages measure the same: the n is 46 px wide and the o 42 px on a 40 px x-height on every page.

## Method

1. **Letters** (`tools/extract.py`). The ink is measured against a smoothed background. Each line's baseline is first
   a straight line through the bottoms of its letters, to find the words. Connected components that overlap horizontally are
   merged (i and its dot, the semicolon); a line with k words is split at its k−1 widest gaps. Where a word has as
   many pieces as letters (counting the fi and ff ligatures as one), they are named in order; other words
   (touching letters, broken hairlines) are aligned to the letters' typical widths by dynamic programming, and
   only the pieces that hold exactly one letter are kept. Then each line's baseline is fitted again, as a
   quadratic through the ink's bottom edge of its named flat-bottomed letters (i m n r h k l u x), so that it
   follows the photographed page's curve. `build/check/page*.png` shows every letter's box and name.
2. **Averaging** (`tools/average.py`). The scale comes from the flat-topped capitals (T I H E B D R), whose
   height is taken as the cap height: 10.7 units per px. Every roman occurrence is placed by its ink's left edge
   and its line's baseline at 2 units per px, aligned by phase correlation to the most typical one and then to
   the mean, the mean put back where the occurrences stood on average, and those that don't resemble the mean are left out. The common letters are the average of 50 to
   150 occurrences; the capitals and figures of one to fifteen.
3. **Spacing** (`tools/spacing.py`). Monotype set the letters on their bodies without kerning, so the gap
   between two neighbours' inks is the first's right side bearing plus the second's left. Between words a
   line's justified word space comes in between, and the first and last letters of a line stand their side
   bearings from the margins. The side bearings are the least-squares fit to all these gaps (about 2,700; o is
   taken as centred), with outliers dropped. The gaps after a full stop that ends a sentence are left out: the
   book spaces wider there. The book's word spaces measure 205 to 277 units (lower quartile and median); the
   font's space is 250.
4. **What the pages don't show**. The text has no roman F K L O P Q U V W X Z, q or 8, and few punctuation
   marks. These come from Metal Time Regular, another cutting of the same design, made to match (`tools/build.py`):
   widened by the median ratio of the shared letters' widths (lowercase 1.049, capitals 1.060, figures 1.088),
   its heights moved piecewise to Wide Time's (descender −209 against −148, x-height 416 against 457, cap height,
   ascender), and its outline moved out by the difference in the shared letters' weight (about 6 units). The
   accented letters are Wide Time's letters with Metal Time's accents, placed relative to the letter as Metal
   Time places them.

   From the screenshots: A B C D E G H I J M N R S T Y, all the lowercase but q, the figures but 8, fi ff,
   , . - ; ( ) ’ (and ‘, turned). From Metal Time: the rest.

   A side bearing measured from n gaps is weighed n : 1 against Metal Time's (widened), so the lowercase keeps
   its measured spacing and a capital seen once takes half of each. The semicolon keeps Metal Time's: the book
   sets a thin space before it, as English printers did.
5. **Outlines**: traced as in the other revivals (`../common/trace.py`).

```bash
python3 tools/extract.py && python3 tools/average.py && python3 tools/spacing.py && python3 tools/build.py
python3 tools/specimen.py
```

## Limitations

- Only the roman. The pages' italic has too few letters for a font (no j k q w x, and few capitals).
- The capitals and figures the pages do show are averaged from few prints (D, E, J, Y, 2, 5, 6, 7 from one
  each), so they are rougher than the lowercase.
- The letters from Metal Time are a German foundry cutting of the narrow Times, widened arithmetically: their
  proportions are a guess at the wide version's, not a record of it.
- The book is photographed, not scanned, at about 40 px to the x-height; fine detail such as the hairlines'
  exact weight is softened by averaging.
