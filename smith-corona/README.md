# Smith-Corona

Digital fonts traced from the type styles of **Smith-Corona**'s office typewriters, as Smith-Corona's salesmen's
book "Type Styles and Keyboards for Smith-Corona Office Typewriters" (1954) shows them. Each of its pages is typed
in one type style, with a paragraph about it, its alphabets and its keyboard's signs. Every character of a
typewriter face is the same width, its pitch, so these fonts are monospaced to match, and text set in them lines
up as it did on the machine.

| Font | Style No. | Pitch | Lines to the inch | Line, in font units |
|---|---|---|---|---|
| Smith-Corona Pica | 1 | 10 to the inch | 6 | 1000 |
| Smith-Corona Pica Italic | 2 | 10 to the inch | 6 | 1000 |
| Smith-Corona Medium Roman | 3 | 9 to the inch | 6 | 900 |
| Smith-Corona Pica Gothic | 4 | 10 to the inch | 6 | 1000 |
| Smith-Corona Large Gothic | 7 | 10 to the inch | 6 | 1000 |
| Smith-Corona Large Pica | 8 | 10 to the inch | 6 | 1000 |
| Smith-Corona Large Italic | 10 | 8 to the inch | 6 | 800 |
| Smith-Corona Book Type | 14 | 10 to the inch | 6 | 1000 |
| Smith-Corona Large Book | 15 | 9 to the inch | 6 | 900 |
| Smith-Corona Elite Gothic | 16 | 12 to the inch | 6 | 1200 |
| Smith-Corona Large Bulletin | 17 | 5 to the inch | 6 | 500 |
| Smith-Corona Old English | 18 | 8 to the inch | 6 | 800 |
| Smith-Corona Print Type | 21 | 8 to the inch | 6 | 800 |
| Smith-Corona Bulletin | 22 | 6 to the inch | 6 | 600 |
| Smith-Corona Micro | 23 | 12 to the inch | 9 | 800 |
| Smith-Corona Multigraph Elite | 24 | 12 to the inch | 6 | 1200 |
| Smith-Corona Multigraph Pica | 25 | 10 to the inch | 6 | 1000 |
| Smith-Corona Radio Gothic | 26 | 8 to the inch | 6 | 800 |
| Smith-Corona Caslon Bulletin | 27 | 5 to the inch | 6 | 500 |
| Smith-Corona Micro Gothic | 28 | 14 to the inch | 9 | 933 |
| Smith-Corona Bulletin Gothic | 29 | 6 to the inch | 6 | 600 |
| Smith-Corona Sight Saver | 30 | 6 to the inch | 6 | 600 |
| Smith-Corona Ultra Micro Elite | 31 | 16 to the inch | 9 | 1067 |
| Smith-Corona Ultra Micro Gothic | 33 | 16 to the inch | 9 | 1067 |
| Smith-Corona Large Elite | 44A | 12 to the inch | 6 | 1200 |
| Smith-Corona Sight Ease | 47 | 6 to the inch | 6 | 600 |
| Smith-Corona Pica Pride | 58 | 10 to the inch | 6 | 1000 |
| Smith-Corona Elite Pride | 59 | 12 to the inch | 6 | 1200 |
| Smith-Corona Empire Type | 65 | 10 to the inch | 6 | 1000 |
| Smith-Corona Elite | 66 | 12 to the inch | 6 | 1200 |
| Smith-Corona Basic Writing | 67 | 6 to the inch | 6 | 600 |
| Smith-Corona Secretariat Elite | 75 | 12 to the inch | 6 | 1200 |

Every character is 600 font units wide. Set a face of p characters to the inch at 120/p points (Pica, 10 to the
inch, at 12 pt; Elite, 12 to the inch, at 10 pt) and it prints at the typewriter's own size. The line spacing is
the one each page states: 9 lines to the inch for the micro types, 3 for the two 5-pitch bulletin types, and 6
for the rest. The files are `fonts/otf/SmithCorona<Face>-Regular.otf` (cubic outlines, unhinted) and
`fonts/ttf/SmithCorona<Face>-Regular.ttf` (quadratic, hinted with [ttfautohint](https://freetype.org/ttfautohint/)),
with `-Italic` for Pica Italic and Large Italic. The faces are at version 1.000 (Ultra Micro Elite and Book Type at 1.001), each given in `VERSIONS` in
[`tools/build.py`](tools/build.py). The source is described in [`scans/README.md`](scans/README.md).

Some things to know about the faces:

- **Small capitals.** Ultra Micro Gothic, Elite Gothic, Pica Gothic and Large Gothic have small capitals on the
  lower-case keys, and the fonts put them there. The pages mix the two sizes freely, so the reader decides
  whether each letter is a capital or a small capital from its height.
- **Capitals only.** Micro Gothic, Radio Gothic, Bulletin and Large Bulletin have no lower case, so the fonts give
  their capitals for the lower-case letters as well.
- **Keyboards.** Most styles are on the standard keyboard No. 1020. The primary-school and bulletin styles on
  No. 20A (Sight Ease, Sight Saver, Bulletin Gothic, Caslon Bulletin) have no 1, !, + or =. Basic Writing, on
  No. 217, has a ÷ and no 1, !, #, %, & or *. On both, the typist used a lower-case l for the 1, and the fonts do
  the same.
  Bulletin and Large Bulletin, on No. 247, have only the capitals, the figures and $ - & / . ,
- **Underscores.** On the pages of Elite, Medium Roman, Print, Sight Ease and Sight Saver, the underscore runs
  into the line below and can't be read apart from it. Their fonts make one from the face's own hyphen, drawn
  across the cell at the depth of the other faces' underscores.
- **Old English** capitals are wider than their cells, as they were on the typewriter: the page spaces its
  alphabet out so that they don't touch.
- **Not made.** The book's two scripts (Script and Medium Roman Script), whose joined letters the reader can't
  yet take apart; the dot-matrix Pin Point and Large Pin Point; the special-order numerals that several pages
  show; and the Teletype, Greek, Russian and Western Union keyboards. Great Primer's page is missing from the scan.

<!-- downloads -->
## Download

**Smith-Corona Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaPica-Regular.ttf)  
![Smith-Corona Pica](specimen/fonts/SmithCoronaPica-Regular.png)

**Smith-Corona Pica Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaPicaItalic-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaPicaItalic-Italic.ttf)  
![Smith-Corona Pica Italic](specimen/fonts/SmithCoronaPicaItalic-Italic.png)

**Smith-Corona Medium Roman**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaMediumRoman-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaMediumRoman-Regular.ttf)  
![Smith-Corona Medium Roman](specimen/fonts/SmithCoronaMediumRoman-Regular.png)

**Smith-Corona Pica Gothic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaPicaGothic-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaPicaGothic-Regular.ttf)  
![Smith-Corona Pica Gothic](specimen/fonts/SmithCoronaPicaGothic-Regular.png)

**Smith-Corona Large Gothic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaLargeGothic-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaLargeGothic-Regular.ttf)  
![Smith-Corona Large Gothic](specimen/fonts/SmithCoronaLargeGothic-Regular.png)

**Smith-Corona Large Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaLargePica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaLargePica-Regular.ttf)  
![Smith-Corona Large Pica](specimen/fonts/SmithCoronaLargePica-Regular.png)

**Smith-Corona Large Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaLargeItalic-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaLargeItalic-Italic.ttf)  
![Smith-Corona Large Italic](specimen/fonts/SmithCoronaLargeItalic-Italic.png)

**Smith-Corona Book Type**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaBook-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaBook-Regular.ttf)  
![Smith-Corona Book Type](specimen/fonts/SmithCoronaBook-Regular.png)

**Smith-Corona Large Book**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaLargeBook-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaLargeBook-Regular.ttf)  
![Smith-Corona Large Book](specimen/fonts/SmithCoronaLargeBook-Regular.png)

**Smith-Corona Elite**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaElite-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaElite-Regular.ttf)  
![Smith-Corona Elite](specimen/fonts/SmithCoronaElite-Regular.png)

**Smith-Corona Elite Gothic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaEliteGothic-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaEliteGothic-Regular.ttf)  
![Smith-Corona Elite Gothic](specimen/fonts/SmithCoronaEliteGothic-Regular.png)

**Smith-Corona Large Bulletin**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaLargeBulletin-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaLargeBulletin-Regular.ttf)  
![Smith-Corona Large Bulletin](specimen/fonts/SmithCoronaLargeBulletin-Regular.png)

**Smith-Corona Old English**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaOldEnglish-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaOldEnglish-Regular.ttf)  
![Smith-Corona Old English](specimen/fonts/SmithCoronaOldEnglish-Regular.png)

**Smith-Corona Print Type**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaPrint-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaPrint-Regular.ttf)  
![Smith-Corona Print Type](specimen/fonts/SmithCoronaPrint-Regular.png)

**Smith-Corona Bulletin**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaBulletin-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaBulletin-Regular.ttf)  
![Smith-Corona Bulletin](specimen/fonts/SmithCoronaBulletin-Regular.png)

**Smith-Corona Micro**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaMicro-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaMicro-Regular.ttf)  
![Smith-Corona Micro](specimen/fonts/SmithCoronaMicro-Regular.png)

**Smith-Corona Multigraph Elite**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaMultigraphElite-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaMultigraphElite-Regular.ttf)  
![Smith-Corona Multigraph Elite](specimen/fonts/SmithCoronaMultigraphElite-Regular.png)

**Smith-Corona Multigraph Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaMultigraphPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaMultigraphPica-Regular.ttf)  
![Smith-Corona Multigraph Pica](specimen/fonts/SmithCoronaMultigraphPica-Regular.png)

**Smith-Corona Radio Gothic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaRadioGothic-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaRadioGothic-Regular.ttf)  
![Smith-Corona Radio Gothic](specimen/fonts/SmithCoronaRadioGothic-Regular.png)

**Smith-Corona Caslon Bulletin**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaCaslonBulletin-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaCaslonBulletin-Regular.ttf)  
![Smith-Corona Caslon Bulletin](specimen/fonts/SmithCoronaCaslonBulletin-Regular.png)

**Smith-Corona Micro Gothic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaMicroGothic-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaMicroGothic-Regular.ttf)  
![Smith-Corona Micro Gothic](specimen/fonts/SmithCoronaMicroGothic-Regular.png)

**Smith-Corona Bulletin Gothic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaBulletinGothic-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaBulletinGothic-Regular.ttf)  
![Smith-Corona Bulletin Gothic](specimen/fonts/SmithCoronaBulletinGothic-Regular.png)

**Smith-Corona Sight Saver**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaSightSaver-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaSightSaver-Regular.ttf)  
![Smith-Corona Sight Saver](specimen/fonts/SmithCoronaSightSaver-Regular.png)

**Smith-Corona Ultra Micro Elite**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaUltraMicroElite-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaUltraMicroElite-Regular.ttf)  
![Smith-Corona Ultra Micro Elite](specimen/fonts/SmithCoronaUltraMicroElite-Regular.png)

**Smith-Corona Ultra Micro Gothic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaUltraMicroGothic-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaUltraMicroGothic-Regular.ttf)  
![Smith-Corona Ultra Micro Gothic](specimen/fonts/SmithCoronaUltraMicroGothic-Regular.png)

**Smith-Corona Large Elite**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaLargeElite-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaLargeElite-Regular.ttf)  
![Smith-Corona Large Elite](specimen/fonts/SmithCoronaLargeElite-Regular.png)

**Smith-Corona Sight Ease**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaSightEase-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaSightEase-Regular.ttf)  
![Smith-Corona Sight Ease](specimen/fonts/SmithCoronaSightEase-Regular.png)

**Smith-Corona Pica Pride**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaPicaPride-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaPicaPride-Regular.ttf)  
![Smith-Corona Pica Pride](specimen/fonts/SmithCoronaPicaPride-Regular.png)

**Smith-Corona Elite Pride**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaElitePride-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaElitePride-Regular.ttf)  
![Smith-Corona Elite Pride](specimen/fonts/SmithCoronaElitePride-Regular.png)

**Smith-Corona Empire Type**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaEmpire-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaEmpire-Regular.ttf)  
![Smith-Corona Empire Type](specimen/fonts/SmithCoronaEmpire-Regular.png)

**Smith-Corona Basic Writing**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaBasicWriting-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaBasicWriting-Regular.ttf)  
![Smith-Corona Basic Writing](specimen/fonts/SmithCoronaBasicWriting-Regular.png)

**Smith-Corona Secretariat Elite**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/otf/SmithCoronaSecretariatElite-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/smith-corona/fonts/ttf/SmithCoronaSecretariatElite-Regular.ttf)  
![Smith-Corona Secretariat Elite](specimen/fonts/SmithCoronaSecretariatElite-Regular.png)

<!-- /downloads -->
