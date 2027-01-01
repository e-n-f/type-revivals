# Olympia

Digital fonts traced from the type faces ("Schriftarten") of **Olympia**'s office typewriters, as Olympia Werke's
brochure of type specimens ("Schriftproben") shows them. Every character of a typewriter face is the same width, its
pitch ("Teilung"): 1.5, 1.8, 2.3 or 2.6 mm. These fonts are monospaced to match, so text set in them lines up as it
did on the machine.

| Font | Schriftart | Pitch | Line, in font units |
|---|---|---|---|
| Olympia Diamant | 1 | 1.8 mm (14.1 to the inch) | 1411 |
| Olympia Kleine Raumspar | 2 | 1.5 mm (16.9 to the inch) | 1693 |
| Olympia Schmale Diamant | 3 | 1.5 mm (16.9 to the inch) | 1693 |
| Olympia Raumspar | 4 | 1.5 mm (16.9 to the inch) | 1693 |
| Olympia Perl | 8 | 2.3 mm (11.0 to the inch) | 1104 |
| Olympia Klein-Pica | 12 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Groß Pica | 20 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Plakatschrift | 28 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Versalien-Perl | 30 | 2.3 mm (11.0 to the inch) | 1104 |
| Olympia Klein-Cursiv | 31 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Versalien-Pica | 32 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Normen-Feinlinie | 40 | 2.3 mm (11.0 to the inch) | 1104 |
| Olympia Normen-Perl | 41 | 2.3 mm (11.0 to the inch) | 1104 |
| Olympia Normen Pica | 43 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Congress-Pica | 83 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Congress-Perl | 84 | 2.3 mm (11.0 to the inch) | 1104 |
| Olympia Schmale Perl | 87 | 2.3 mm (11.0 to the inch) | 1104 |
| Olympia Schmale Cursiv | 89 | 2.3 mm (11.0 to the inch) | 1104 |
| Olympia Normen Diamant | 90 | 1.8 mm (14.1 to the inch) | 1411 |
| Olympia Congress-Modern-Pica | 91 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Cursiv-Congress-Pica | 93 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Telegraphie | 94 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Telegraphie-Doppelalphabet | 95 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Pica Spezial | 97 | 2.6 mm (9.8 to the inch) | 977 |
| Olympia Congress-Modern-Perl | 98 | 2.3 mm (11.0 to the inch) | 1104 |

Each line is 1/6 inch, as in the brochure's samples. The files are `fonts/otf/Olympia<Face>-Regular.otf` (cubic
outlines, unhinted) and `fonts/ttf/Olympia<Face>-Regular.ttf` (quadratic, hinted with
[ttfautohint](https://freetype.org/ttfautohint/)), with `-Italic` for Klein-Cursiv, Schmale Cursiv and
Cursiv-Congress-Pica. The four Normen faces lean too, but are Olympia's upright DIN faces, so they are Regular with
an italic angle. The faces are at version 1.000, each given in `VERSIONS` in [`tools/build.py`](tools/build.py).
The source is described in [`scans/README.md`](scans/README.md).

Some things to know about the faces:

- **No zero.** Most of these keyboards have no 0 key: the typist used a capital O. The fonts do the same, with 0
  mapped to the O glyph. Normen-Feinlinie, on a US keyboard, has a real 0, and Telegraphie-Doppelalphabet a slashed
  one, which these fonts use.
- **Small capitals.** Versalien-Perl and Versalien-Pica have small capitals in place of lower case, and the fonts put
  them there.
- **Capitals only.** Telegraphie and Telegraphie-Doppelalphabet have no lower case, so the fonts give their
  capitals for the lower-case letters as well.
- **Not made.** Keys that print more than one character (the "DM" and "1/" keys), the accents that a typist typed
  over another letter, and the characters some keyboards have that no specimen line shows.

The brochure justifies its paragraphs with half-space steps between words, so the reader places each word on its
own grid of cells.

<!-- downloads -->
## Download

**Olympia Diamant**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaDiamant-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaDiamant-Regular.ttf)  
![Olympia Diamant](specimen/fonts/OlympiaDiamant-Regular.png)

**Olympia Kleine Raumspar**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaKleineRaumspar-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaKleineRaumspar-Regular.ttf)  
![Olympia Kleine Raumspar](specimen/fonts/OlympiaKleineRaumspar-Regular.png)

**Olympia Schmale Diamant**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaSchmaleDiamant-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaSchmaleDiamant-Regular.ttf)  
![Olympia Schmale Diamant](specimen/fonts/OlympiaSchmaleDiamant-Regular.png)

**Olympia Raumspar**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaRaumspar-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaRaumspar-Regular.ttf)  
![Olympia Raumspar](specimen/fonts/OlympiaRaumspar-Regular.png)

**Olympia Perl**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaPerl-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaPerl-Regular.ttf)  
![Olympia Perl](specimen/fonts/OlympiaPerl-Regular.png)

**Olympia Klein-Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaKleinPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaKleinPica-Regular.ttf)  
![Olympia Klein-Pica](specimen/fonts/OlympiaKleinPica-Regular.png)

**Olympia Groß Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaGrossPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaGrossPica-Regular.ttf)  
![Olympia Groß Pica](specimen/fonts/OlympiaGrossPica-Regular.png)

**Olympia Plakatschrift**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaPlakatschrift-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaPlakatschrift-Regular.ttf)  
![Olympia Plakatschrift](specimen/fonts/OlympiaPlakatschrift-Regular.png)

**Olympia Versalien-Perl**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaVersalienPerl-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaVersalienPerl-Regular.ttf)  
![Olympia Versalien-Perl](specimen/fonts/OlympiaVersalienPerl-Regular.png)

**Olympia Klein-Cursiv Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaKleinCursiv-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaKleinCursiv-Italic.ttf)  
![Olympia Klein-Cursiv Italic](specimen/fonts/OlympiaKleinCursiv-Italic.png)

**Olympia Versalien-Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaVersalienPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaVersalienPica-Regular.ttf)  
![Olympia Versalien-Pica](specimen/fonts/OlympiaVersalienPica-Regular.png)

**Olympia Normen-Feinlinie**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaNormenFeinlinie-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaNormenFeinlinie-Regular.ttf)  
![Olympia Normen-Feinlinie](specimen/fonts/OlympiaNormenFeinlinie-Regular.png)

**Olympia Normen-Perl**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaNormenPerl-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaNormenPerl-Regular.ttf)  
![Olympia Normen-Perl](specimen/fonts/OlympiaNormenPerl-Regular.png)

**Olympia Normen Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaNormenPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaNormenPica-Regular.ttf)  
![Olympia Normen Pica](specimen/fonts/OlympiaNormenPica-Regular.png)

**Olympia Congress-Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaCongressPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaCongressPica-Regular.ttf)  
![Olympia Congress-Pica](specimen/fonts/OlympiaCongressPica-Regular.png)

**Olympia Congress-Perl**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaCongressPerl-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaCongressPerl-Regular.ttf)  
![Olympia Congress-Perl](specimen/fonts/OlympiaCongressPerl-Regular.png)

**Olympia Schmale Perl**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaSchmalePerl-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaSchmalePerl-Regular.ttf)  
![Olympia Schmale Perl](specimen/fonts/OlympiaSchmalePerl-Regular.png)

**Olympia Schmale Cursiv Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaSchmaleCursiv-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaSchmaleCursiv-Italic.ttf)  
![Olympia Schmale Cursiv Italic](specimen/fonts/OlympiaSchmaleCursiv-Italic.png)

**Olympia Normen Diamant**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaNormenDiamant-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaNormenDiamant-Regular.ttf)  
![Olympia Normen Diamant](specimen/fonts/OlympiaNormenDiamant-Regular.png)

**Olympia Congress-Modern-Pica**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaCongressModernPica-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaCongressModernPica-Regular.ttf)  
![Olympia Congress-Modern-Pica](specimen/fonts/OlympiaCongressModernPica-Regular.png)

**Olympia Cursiv-Congress-Pica Italic**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaCursivCongressPica-Italic.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaCursivCongressPica-Italic.ttf)  
![Olympia Cursiv-Congress-Pica Italic](specimen/fonts/OlympiaCursivCongressPica-Italic.png)

**Olympia Telegraphie**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaTelegraphie-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaTelegraphie-Regular.ttf)  
![Olympia Telegraphie](specimen/fonts/OlympiaTelegraphie-Regular.png)

**Olympia Telegraphie-Doppelalphabet**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaTelegraphieDoppelalphabet-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaTelegraphieDoppelalphabet-Regular.ttf)  
![Olympia Telegraphie-Doppelalphabet](specimen/fonts/OlympiaTelegraphieDoppelalphabet-Regular.png)

**Olympia Pica Spezial**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaPicaSpezial-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaPicaSpezial-Regular.ttf)  
![Olympia Pica Spezial](specimen/fonts/OlympiaPicaSpezial-Regular.png)

**Olympia Congress-Modern-Perl**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/otf/OlympiaCongressModernPerl-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/olympia/fonts/ttf/OlympiaCongressModernPerl-Regular.ttf)  
![Olympia Congress-Modern-Perl](specimen/fonts/OlympiaCongressModernPerl-Regular.png)

<!-- /downloads -->
