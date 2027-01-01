# Teletype

A digital font traced from the printouts of the **Teletype** Model 33 and 35 printing terminals, the
time-sharing terminals of the 1960s and 70s. Their type box holds one face of 64 characters: capitals, digits
and signs, with a slashed zero and ASCII-1963's up arrow (↑) where later ASCII has the circumflex. It prints
10 characters to the inch and 6 lines to the inch. The font is monospaced to match: set at 12 pt, it prints at
the Teletype's own size.

There are two fonts, from two kinds of printout:

| Font | Pitch | Lines to the inch | Line, in font units | Looks like |
|---|---|---|---|---|
| Teletype | 10 | 6 | 1000 | A sans, serifs only on I and J, with a slashed zero, as heavily inked printouts in a book and newsletters show it |
| Teletype Fresh Ribbon | 10 | 6 | 1000 | A light slab serif with a plain zero, another type box's design, as a fresh ribbon prints it |

## Teletype

The source is the Teletype listings and runs reproduced in John G. Kemeny and Thomas E. Kurtz's *BASIC
Programming*, from Dartmouth's time-sharing system. Each character is the average of its prints there: about 300 of
the zero, but only two each of ↑ and %, and three of >, so those few are rougher than the rest. The book never
prints `!` or `&` and prints the apostrophe once, so those three come from other Teletypes' printouts, in the
newsletters *People's Computer Company* (1972–73) and *Dr. Dobb's Journal* (1976): 18 prints of `!`, 67 of the
apostrophe, and a single `&`, which is the roughest character in the font. Those printouts' capitals are shorter
and wider than the book's, and some are heavily inked, so the newsletters' prints are scaled and thinned to the
book's before they are averaged, and the font takes nothing else from them.

## Teletype Fresh Ribbon

Not every Teletype's type box holds the same design. The book's is a sans, with serifs only on I and J; some
other Model 33s print a monoline slab serif, serifs on E, F, H, T and the rest, with a plain zero. This font is
that slab serif, traced from two crisp printouts: a Teletype listing of an 8080 program reproduced in *Dr.
Dobb's Journal* (September 1976), and a
photograph of a Model 33 printing a bulletin board's messages in 2019. The photograph is flattened first, line by
line, with [`tools/flatten.py`](tools/flatten.py): see [`scans/README.md`](scans/README.md).

It has only what those two printouts show: the capitals but Q, the digits, and `! # ( ) + , - / : ; = [ ]`.
`(`, `+`, `;` and `Y` are printed once each, so those four are the roughest. The rest of ASCII is not yet made.

## Both fonts

- **Capitals only.** The Teletype has no lower case, and prints capitals for the lower-case codes; so does the
  font.
- **Up arrow.** Teletype's ↑ is at both its own code (U+2191) and the circumflex's (`^`), where a Teletype has it.
- **Not yet made.** No printout used for Teletype shows `@`, `[`, `\`, `]`, `_` (the Teletype's ←), so that font
  has no glyph for them yet; Teletype Fresh Ribbon lacks those listed above.
- **Levelled.** A Teletype prints each character a little above or below the line, by its slot in the type box
  and by chance. The font sets the characters on one line, as the other revivals here do.

The files are `fonts/otf/Teletype-Regular.otf` and `fonts/otf/TeletypeFreshRibbon-Regular.otf` (cubic outlines,
unhinted), and the same names in `fonts/ttf/` (quadratic, hinted with
[ttfautohint](https://freetype.org/ttfautohint/)). Teletype is at version 1.001 and Teletype Fresh Ribbon at
1.000, given in `VERSIONS` in [`tools/build.py`](tools/build.py). The sources are described in
[`scans/README.md`](scans/README.md).

<!-- downloads -->
## Download

**Teletype**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/otf/Teletype-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/ttf/Teletype-Regular.ttf)  
![Teletype](specimen/fonts/Teletype-Regular.png)

**Teletype Fresh Ribbon**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/otf/TeletypeFreshRibbon-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/ttf/TeletypeFreshRibbon-Regular.ttf)  
![Teletype Fresh Ribbon](specimen/fonts/TeletypeFreshRibbon-Regular.png)

<!-- /downloads -->
