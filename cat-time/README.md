# Cat Time

Digital fonts traced from the **Times of the Graphic Systems C/A/T phototypesetter**, the machine that
`troff` was written for and that set the Bell Laboratories Unix documentation of the 1970s. The C/A/T exposed each
character from a film strip through a lens for each point size, so every size is the same drawing scaled. Graphic
Systems redrew Times for it. Compared with the metal type ([Metal Time](../metal-time/)) at the same cap height, its
ascenders are short, stopping about 10 units below the capitals where Metal Time's rise above them; the roman's
descenders are a little shorter still (−141 units against −150); and its italic is less sloped (about 13° against
16°). Its x-height is the same as Metal Time's, 0.69 of the cap height.

The fonts are traced from about 1.8 million characters of text in the PCS **MUNIX** manuals (Volume I and
Volumes 2A and 2B), photocopies of the Seventh Edition documents scanned at 600 dpi by the Internet Archive:

- <https://archive.org/details/h42_PCS_MUNIX_Volume_I>
- <https://archive.org/details/h42_PCS_MUNIX_Programmers_Manual_Volume_2A>
- <https://archive.org/details/h42_PCS_MUNIX_Programmers_Manual_Volume_2B>

No single page of these is good enough to trace, but each glyph is the average of up to 500 of its occurrences.
Their advance widths are exact: they are troff's own width tables for the C/A/T.

| Font | Files |
|---|---|
| Cat Time Regular | `fonts/otf/CatTime-Regular.otf`, `fonts/ttf/CatTime-Regular.ttf` |
| Cat Time Italic | `fonts/otf/CatTime-Italic.otf`, `fonts/ttf/CatTime-Italic.ttf` |
| Cat Time Bold | `fonts/otf/CatTime-Bold.otf`, `fonts/ttf/CatTime-Bold.ttf` |

The `.otf` files have the fitted cubic Béziers and are unhinted. The `.ttf` files have quadratic outlines and are
hinted with [ttfautohint](https://freetype.org/ttfautohint/), as in [Metal Pal](../metal-pal/). The fonts have 1000
units per em. The C/A/T's Times is large on its body (troff's widths put the n at 583 units, against 500 in Times New
Roman), so the fonts are scaled by 0.875 to the cap height of standard Times (its flat capitals 655 units tall, as
in Times New Roman and Metal Time), and set with the lower case on the baseline. So Cat Time, Metal Time and
Times New Roman match at the same point size. To set Cat Time as troff did on the C/A/T, set it 1.14 times as
large (11.4 points for troff's 10).

<!-- downloads -->
## Download

**Cat Time Regular**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/cat-time/fonts/otf/CatTime-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/cat-time/fonts/ttf/CatTime-Regular.ttf)  
![Cat Time Regular](specimen/fonts/CatTime-Regular.png)

**Cat Time Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/cat-time/fonts/otf/CatTime-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/cat-time/fonts/ttf/CatTime-Italic.ttf)  
![Cat Time Italic](specimen/fonts/CatTime-Italic.png)

**Cat Time Bold**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/cat-time/fonts/otf/CatTime-Bold.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/cat-time/fonts/ttf/CatTime-Bold.ttf)  
![Cat Time Bold](specimen/fonts/CatTime-Bold.png)

<!-- /downloads -->

## Character set

Each font has the characters of its C/A/T font, as troff's width tables list them: a–z, A–Z, the figures,
`! $ % & ( ) ‘ ’ * + - . , / : ; = ? [ ] |`, the ligatures fi fl ff ffi ffl (in `liga`), and • □ — _ ¼ ½ ¾ ° † ′ ¢
® © and the minus −. As in troff, `'` and `` ` `` are the closing and opening quotation marks ’ and ‘.

Each font also has the C/A/T's special font, which troff fell back on for the characters the Times fonts lack:
`" # < > @ \ ^ { } ~`, § ‡ and the acute and grave accents, the Greek alphabet (lower case and the capitals that
differ from Latin ones), the mathematical symbols (≤ ≥ ≠ ≡ ≃ ∼ ± × ÷ → ← ↑ ↓ ∞ ∫ √ ∂ ∇ ∈ ⊂ ⊃ ⊆ ⊇ ∪ ∩ ∝ ∅ ¬ and
the rest), the pointing hands, the Bell System sign, and the pieces of troff's big brackets. As in troff, these are
the same upright glyphs in all three fonts, at the special font's widths (`ftS.c`). There are no accented letters:
troff made them by overstriking. There is no kerning, because the C/A/T had none.

## How the fonts are made

Everything is under `tools/` and runs from this directory (`cat-time/`). The page scans are not kept here: the
harvest downloads each page from the Internet Archive, cuts it up and deletes it.

1. **Characters** (`tools/abbyy.py`, `tools/harvest.py`). The Internet Archive's OCR (ABBYY FineReader XML) gives
   every character it read with its box. On each page (1,108 in all) the ink is split into connected pieces, and
   each piece goes to the character box that holds it. Characters that share a piece are kept only if they are
   one of troff's ligatures; other touching letters are left out.
2. **Styles** (`tools/words.py`, `tools/fit.py`). The OCR doesn't mark bold, and marks italic unreliably. Each
   word's slant is measured (the shear that makes its strokes sharpest): italic leans 0.20, roman 0. Stroke
   weight alone can't find the bold: the copies' ink varies too much across a page. So bold is found by shape
   (`tools/boldness.py`). Each lower-case letter of an upright word is compared with the roman average and with
   the bold of the manual's own font specimens (below), and a word is bold where its letters match the bold
   better and closely (correlation at least 0.955, a threshold set from words checked by eye). That finds 573
   bold words, mostly headings and program keywords.
3. **Sizes and side bearings** (`tools/fit.py`). troff put each character at the previous one's position plus
   its width, `round(w × size / 6)` units of 1/432 inch, with `w` from its width table (`ft[RIB].c` in the
   Seventh Edition source, in 1/36 em). So the ink's left edges of two neighbours in a word differ by that width
   plus the difference of their left side bearings. Least squares over 650,000 such pairs gives every line's
   point size and every glyph's left side bearing. The fit leaves 0.65/36 em per pair. The sizes come out at 8
   and 10 points within a few percent, which shows that the scans are 1:1 at 600 dpi, except on a few
   photo-reduced pages (the troff tutorial is at 92%).
4. **Averages** (`tools/average.py`). Each occurrence is scaled to font units by its line's size (12 units per
   pixel at 10 points) and placed by its ink edge and fitted side bearing. Occurrences are aligned to their
   reference by phase correlation: the manual's Table I print at 12 points where there is one, else the sample that
   best matches the others (aligning to the mean of a few samples leaves them apart). Samples that then don't match
   the reference closely are dropped (misread characters, words in the wrong style, damage). The rest are aligned
   again to their mean and averaged; sizes nearest 10 points come first, up to 500. Italic and bold punctuation
   comes from the specimens alone (and the hyphen and slash from inside words): troff usually switches back to
   roman before the punctuation that follows an italic or bold word.
   Capitals whose height isn't the style's cap height are left out first: the manuals set "UNIX" and other words
   in capitals two points smaller than their line (`\s-2`), and such X's and W's had made those letters small.
   A glyph whose side bearing rests on fewer than 5 letter pairs, and every figure, (the figures, which all share one width, and
   rare capitals) is centred in troff's width instead.
7. **Sizes and centring.** The italic's lower case and the whole bold came out smaller than the roman (their
   averages take their scale from fewer samples), where the manual's Table I and the book set the three at one
   size. They are scaled to the manual's proportions: the italic's x-height to 0.975 of the roman's, the bold's
   to 1.03, and the italic's and bold's capitals and figures to 1.01 and 1.02 of the roman's cap height. Each
   italic and bold flat-topped capital is brought to exactly that height, standing on the baseline. Symmetric signs ($ - − + = — and
   the like), and ! and ?, are centred in troff's widths, and those of no fixed height (• - − + = — * ° □) vertically where the
   roman's are. The one-stem letters i l j, whose many samples blur sideways in the average, are thinned less where their stems
   would come out lighter than the style's n h m u (the italic i and l by about 9 units). A j whose side bearing rests on few letter pairs (the bold's) has its stem placed
   where the i's is, by the same right side bearing. Each italic and bold figure is as tall as the roman's, in proportion to the cap heights; the 4,
   whose thin apex blurs away in the averages, is as tall as the 1. The italic is scaled in height only: its
   widths already match its printed ink, as the roman's do. Glyphs from the book are scaled by its x-height to the
   same proportions. The parentheses reach from 0.11 cap height below the baseline to 0.14 above the
   capitals, centred on them, as the Fifth Edition's permuted index prints them (99 measured; the MUNIX manuals
   agree within their spread); the thinning had taken their tips.
8. **Alignment** (`align` in `tools/build.py`). Averages of few or scattered samples, and the book's glyphs, came
   out a few to tens of units too high or low. So every flat-topped capital is set with its top on the cap
   height (the flat capitals' own height above the baseline where the n sits). Round capitals, A and the figures
   are set by their bottoms (the Q by its bowl, as high as the O), and so is the lower case from few samples or
   from the book; the descenders g j p q y
   and the italic f are set by their tops. Each glyph keeps the overshoot of the same glyph in the roman, where it
   is well sampled. The italic ligatures are set by their tops, as high as the f, the upright ones on the baseline, and all start
   where the single f does
   (the italic fi, from the book, sat too far right).
   The manual's own font specimens are added to every average (`tools/specimens.py`): Table I of the
   Nroff/Troff User's Manual (vol. 2A, p. 258, each font's alphabets, figures, punctuation and special
   characters at 12 points) and the troff tutorial's font lines (p. 267). They are cut by the widths troff set
   them with, as the OCR can't read their special characters; the punctuation and special characters, which stand
   apart, by their connected pieces. They are the bold's only source for most of its
   capitals, figures and special characters.
   Bold and italic also come from crops of other troff manuals that the user cut out (`tools/crops.py`): the
   Fifth Edition manual's bold (`scans/v5-bold/`) and italic (`scans/v5-italic/`), and the 4.2BSD Programmer's
   Supplementary Documents' bold (`scans/bsd42-bold/`), about 4,400 letters in all. They have no OCR: each letter is
   recognised by matching it against the fonts built so far at its line's x-height (the shortest cluster of
   letter heights), and kept only where it clearly matches one letter, of about the width of that letter's
   template. The bold $ comes from two crops of "$1" and "$2" (`scans/v5-bold-dollar/`), sized by their figures.
   The Fifth Edition's bold crops hold some roman, so their letters must match the bold better than the
   roman; 1 l I i need a wider margin. Wherever there are at least 10 crops of a glyph, it is averaged from them
   alone: they are sharper than the MUNIX copies, whose blur filled the bold a's and e's small counters. Their thin
   strokes sometimes break up, though: where that average loses part of a stroke that the MUNIX copies and
   specimens print solidly (the bold g's lower loop, 2 and 3), both are averaged together. The crops print about
   14 units lighter than the MUNIX copies (the stems of n m u o e, in all three sources), so their samples are
   placed 14 units further right, and each glyph is thinned, and raised, by 14 units less in proportion to its
   crops' share. They are scanned coarsely (a pixel is about 27 units), so their averages are smoothed by up to
   10 units before tracing.
5. **Weight** (`tools/build.py`). Photocopying spreads the ink. Against the sharper print of the same Table I in
   the book *Word Processing on the UNIX System* (`scans/wp-table1-*.png`), the averaged stems of n u h m are
   heavier by about 0.05 of the x-height. Every glyph's outline is moved inwards by half that, about 15 units.
   The spread is a property of the copies, the same in every font at the same size, so it is measured on the
   roman, where the samples are best.
6. **The special font** (`tools/special.py`). Its glyphs come from the book's sharp print of the special font in
   Table I. The ASCII characters that the MUNIX text has at least ten prints of (`" # < > \ { } _`) are averaged
   with those, which also set the scale of the book's screenshot (×1.29 against its roman's, from # < > { }).
   The τ, which the book's table lacks, comes from Table II of the troff manual (MUNIX vol. 2A, p. 259), sized to
   the π; the ↑, which no print shows, is the ↓ turned. Table II's other prints, matched to the book's by their
   printed troff names, came out too heavy to average with the book's.
6. **Outlines**: traced as in Metal Pal (`common/trace.py`). A roman or italic glyph with fewer than 8 good
   occurrences is traced instead from the book's Table I, scaled to the same size. It is placed at its fitted
   side bearing where at least 20 letter pairs measure it. Otherwise it goes where troff put it in the book's
   line, from that line's pen positions, less the line's offset from the manuals' fit (measured on the line's
   well-measured glyphs). A glyph is centred in troff's width only where its line has too few of those. The bold never is: the book's "bold" is not the C/A/T's. Its `\fB`
   slot held a monospaced font, and its bold is overprinted roman. So every bold glyph comes from the
   manuals, however few its samples. Roman and italic punctuation and special characters need 50 samples, as
   scattered prints of them in running text average to a blur (the roman $ sat low).
   `tools/wpbook.py` cuts the book's lines into characters at the thinnest column near each boundary that
   troff's widths predict.

```
pip install -r requirements.txt
python3 tools/abbyy.py                                        # build/ia: the OCR, 35 MB
python3 tools/harvest.py Programmers_Manual_Volume_2A 0 398   # build/occ, about an hour per volume
python3 tools/harvest.py Programmers_Manual_Volume_2B 0 296
python3 tools/harvest.py Volume_I 0 414
python3 tools/words.py                                        # build/words.pkl
python3 tools/fit.py                                          # build/fit.pkl (styles by slant and widths)
python3 tools/boldness.py                                     # build/boldness.pkl (bold by shape)
python3 tools/fit.py                                          # again, with the bold words
python3 tools/average.py                                      # build/avg (about an hour)
python3 tools/build.py                                        # fonts/otf, fonts/ttf
python3 tools/specimen.py                                     # specimen/
python3 ../scripts/font_links.py
```

The harvest keeps every character's crop, about 3.8 GB in `build/occ`. Each font's version is in `VERSIONS` in
`tools/build.py`; raise it whenever that font changes, as [CONTRIBUTING.md](../CONTRIBUTING.md) requires.

### Checking against the scans

[`specimen/compare-munix.png`](specimen/compare-munix.png) shows the troff tutorial's own font lines (MUNIX
vol. 2A, p. 267, `scans/munix-2a-0267-fonts.png`), each above the same text set in the fonts at troff's size there
and from the same starting point. The letters and their spacing line up along the lines.

## Limitations

- The shapes are averages of blurred photocopies of 8- and 10-point type: thin hairlines and serif tips are
  softer and rounder than the C/A/T's film. The weight is matched to the book's print, which has some ink
  spread of its own.
- Bold and italic are a small share of the text (a few hundred words each that pass every test). The italic's
  capitals, figures and special characters are mostly from the book's Table I. The bold's capitals and figures
  rest on 2 to 20 samples, and its special characters, `&` and `=` on the single print of each in the manual's
  Table I: they are rougher than the lower case, and the bold em dash is faint.
- The special font's glyphs, other than the ASCII ones in the list above, rest on a single print each: the book's
  (and the τ on Table II's).
- Roman and italic glyphs taken from the book's Table I (• □ ¼ ½ ¾ ° † ′ ¢ ® ©, the roman Q and ffl, and much of
  the italic) are placed by the book's line, not measured in the manuals; the italic figures and special
  characters, whose lines have too few measured glyphs, are centred.
- Letters that always touch a neighbour (the italic f) have few clean samples.

The fonts are called *Cat Time* (C/A/T Times) because *Times* is a trademark of Monotype. The name appears here only to identify
the historical type the fonts are traced from. This project is not affiliated with the trademark owner, Graphic
Systems, Bell Laboratories, PCS or the Internet Archive.

## The italic's hairlines

From 1975 on, the C/A/T's italic prints without some of its thinnest joins: the i's hooked foot and the h's arch
where it leaves the stem are lost, or nearly, in Research and USG documents of 1975-79 and in Berkeley's Apple II
manual (1978). The Fifth Edition title page (June 1974) and the book *Word Processing on the UNIX System* show them
whole. Cat Time follows the manuals: its italic i, like its h, l and k, is averaged from them, as the type looked in
Bell Labs and Berkeley documents of the time.
