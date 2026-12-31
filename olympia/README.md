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
