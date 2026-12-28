# Composer

Digital fonts traced from the type of IBM's **Selectric Composer**, the proportionally spacing typewriter
that set justified, typeset-looking text from interchangeable type elements, as IBM's *Selectric Composer
Type Style Portfolio* shows it. The fonts are set on the Composer's own unit widths, so text set in them spaces
as the machine spaced it.

| Font | Recreates | Version |
|---|---|---|
| Composer Press Roman Regular | Press Roman Medium, 11 point (PR-11-M) | 1.000 |
| Composer Press Roman Italic | Press Roman Italic, 11 point (PR-11-I) | 1.000 |
| Composer Press Roman Bold | Press Roman Bold, 11 point (PR-11-B) | 1.000 |
| Composer Press Roman Bold Italic | Press Roman Bold Italic, 11 point (PR-11-BI) | 1.000 |

The files are `fonts/otf/ComposerPressRoman-<Style>.otf` (cubic outlines, unhinted) and
`fonts/ttf/ComposerPressRoman-<Style>.ttf` (quadratic, hinted with [ttfautohint](https://freetype.org/ttfautohint/)
at 8–50 px). The four make one family, linked as Regular, Italic, Bold and Bold Italic.

Press Roman is the first of the portfolio's faces done; the others (Aldine Roman, Baskerville, Bodoni Book,
Century, Classified News, Copperplate Gothic, Journal Roman, Pyramid, Theme and Univers) are to follow.

<!-- downloads -->
## Download

**Composer Press Roman**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/otf/ComposerPressRoman-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/ttf/ComposerPressRoman-Regular.ttf)  
![Composer Press Roman](specimen/fonts/ComposerPressRoman-Regular.png)

**Composer Press Roman Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/otf/ComposerPressRoman-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/ttf/ComposerPressRoman-Italic.ttf)  
![Composer Press Roman Italic](specimen/fonts/ComposerPressRoman-Italic.png)

**Composer Press Roman Bold**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/otf/ComposerPressRoman-Bold.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/ttf/ComposerPressRoman-Bold.ttf)  
![Composer Press Roman Bold](specimen/fonts/ComposerPressRoman-Bold.png)

**Composer Press Roman Bold Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/otf/ComposerPressRoman-BoldItalic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/composer/fonts/ttf/ComposerPressRoman-BoldItalic.ttf)  
![Composer Press Roman Bold Italic](specimen/fonts/ComposerPressRoman-BoldItalic.png)

<!-- /downloads -->

## Size and spacing

The Composer moves its carriage on by each character's width, a whole number of units; the unit is set for
the element's size: 1/96 inch for 7 and 8 point, 1/84 inch for 9 and 10, 1/72 inch for 11 and 12. The fonts are
traced from the 11-point elements, so their em is 11 units: they have 1100 units to the em, a Composer unit
100 of them, and every advance is a whole number of units. The word space is 3 units (the specimens, justified,
stretch it to between 2.75 and 4.1).

The escapement is the machine's, by the key, not the element's: every style prints the same widths (the
lower case's, measured in all four styles, agree to a few hundredths of a unit), and one table serves all four:

| Units | Characters |
|---|---|
| 3 | `i j l , . ; ‘ ’` |
| 4 | `I f r s t ! ( ) - / :` |
| 5 | `J a c e g v z ? [ ] †` |
| 6 | `P S b d h k n o p q u x y 0 1 2 3 4 5 6 7 8 9 $ * +` |
| 7 | `B C E F L T Z =` |
| 8 | `A D G H K N O Q R U V X Y w % & @ ¼ ½ ¾ –` |
| 9 | `M W m` |

The widths are fitted (`tools/units.py`) from every pair of neighbours within a word, in every specimen of
Press Roman at every size (7 to 11 point) and in every style: within a word, from one character's ink's left
edge to the next's is the first's width plus the difference of their left side bearings. The figures are
tabular, 6 units each. The capitals and signs print mostly in the specimens' character-set lines, once a
specimen, so their widths are less sure than the lower case's: those of `A G L N O T W X ! : ; ? @ – †` fit nearer a half unit than a whole one, and are rounded to
the nearer whole unit.

## Character set

Each font has the Composer's 88 characters: `A–Z a–z 0–9` and `$ . , - ‘ ’ : ; ! ? * ½ ¼ ¾ – ( ) [ ] = † / + % & @`,
with `'` and `` ` `` answering for `’` and `‘` (the element has no straight quotes).

## How the fonts are made

Everything is under `tools/` and runs from this directory (`composer/`). The scans are in `scans/`, and
[`scans/README.md`](scans/README.md) says where they came from.

```bash
pip install -r requirements.txt
python3 tools/read.py        # build/occ-<Face>.pkl: every character of every source line, matched to its text
python3 tools/units.py       # build/units-<Face>.json: the unit widths and side bearings
python3 tools/build.py       # fonts/otf, fonts/ttf
python3 tools/specimen.py    # specimen/
python3 ../scripts/font_links.py   # the download lists and their specimen lines
```

1. **Reading** (`read.py`, with the blocks of text and what they say in `sources.py`). Each specimen's
   character set (three lines) and its paragraph, set three times (solid, 1 point and 2 point leaded), are
   read. A block's lines are found by fitting evenly spaced baselines to its ink (set solid, the lines touch);
   each line's own baseline is then fitted through its letters' bottoms, since the scans lean a little. The
   ink is cut into connected pieces, and pieces that overlap across (along the italic's slant) are one
   character. A line whose characters are as many as its text's is matched to it; the few that aren't are left
   out.
2. **Widths** (`units.py`), as above.
3. **Averaging and tracing** (`build.py`, with `common/glyphs.py` and `common/trace.py`). Every print of a
   character at 11 point (up to 80 of a lower-case letter, one of a sign) is scaled to font units, its ink's
   left edge and its baseline lined up, aligned by phase correlation and averaged, which cancels most of the
   printing's and the scan's noise; the 50 % contour is traced into Bézier curves.

[`specimen/press-roman.png`](specimen/press-roman.png) sets three lines of the 11-point paragraph in each style,
under the portfolio's own; [`specimen/press-roman-charset.png`](specimen/press-roman-charset.png) shows each
style's character set.
