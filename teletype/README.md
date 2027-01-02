# Teletype

Digital fonts traced from the printouts of **Teletype** printing terminals, the time-sharing terminals of the
1960s and 70s. Each prints one face of 64 characters: capitals, digits and signs, with ASCII-1963's up arrow (↑)
where later ASCII has the circumflex. They print 10 characters to the inch and 6 lines to the inch. The fonts are
monospaced to match: set at 12 pt, they print at the Teletype's own size.

There are three fonts, of two type designs:

| Font | Design | Pitch | Lines to the inch | Line, in font units | Looks like |
|---|---|---|---|---|---|
| Teletype | Murray, the Model 28 and 35 typebox's | 10 | 6 | 1000 | Tall and narrow, its thin serifs mostly lost in heavy ink, with a slashed zero |
| Teletype Fresh Ribbon | The Model 33 typewheel's | 10 | 6 | 1000 | Shorter and wider, with plain serifs and a plain zero, as a fresh ribbon prints it |
| Teletype Light | The Model 33 typewheel's | 10 | 6 | 1000 | The same design printed light and sharp, with a slashed zero |

## The two designs

The Model 35, like the earlier Model 28, prints from a typebox: a flat box of separate metal pallets, one for each
character. The Model 33 prints from a typewheel, a small cylinder. Their letters are not the same:

| | Murray (typebox) | Model 33 (typewheel) |
|---|---|---|
| `3` | Flat top | Round top |
| `6` and `9` | The stroke curls across to close the bowl, like a loop | The bowl closes on a plain curved stem |
| Capitals | Tall and narrow | About a tenth shorter and wider |
| Seen here in | *BASIC Programming*, Bemer's 1966 memo | The TSS/8 guide, both newsletters, *Interface*, HP's code sheets, the 2019 photograph |

"Murray" is the name given to this design, Teletype's type style 101, by the
[teletypewriter-fonts](https://github.com/rand-projects/teletypewriter-fonts) project, whose microscope
photographs of typebox pallets show it in the metal. Redrawn from those photographs, the metal's letters have
the book's proportions to within about 1%, measured between the centres of their strokes, which ink doesn't
move. They have thin serifs on most capitals: the book's prints look like a sans, with serifs only on I and J,
because heavy ink has swallowed the rest.

The sources rarely name their machines. The Model 33 design is called that because the 2019 photograph is of a
Model 33, and the other printouts in the right-hand column print the same letters; no photograph of a Model 33
typewheel sharp enough to trace has turned up. The book's printouts are taken to be a Model 35's, from their
letters. Typebox pallets could be swapped one by one, so a given machine's box may have been mixed.

The zero doesn't tell the designs apart. In both, some machines slash the digit 0 and others the letter O.

## Teletype

The source is the Teletype listings and runs reproduced in John G. Kemeny and Thomas E. Kurtz's *BASIC
Programming*, from Dartmouth's time-sharing system. Each character is the average of its prints there: about 300
of the zero, but only two each of ↑ and %, and three of >, so those few are rougher than the rest. The book
never prints `!` or `&` and prints the apostrophe once, so those three come from other Teletypes' printouts, in
the newsletters *People's Computer Company* (1972–73) and *Dr. Dobb's Journal* (1976): 18 prints of `!`, 67 of
the apostrophe, and a single `&`, which is the roughest character in the font. Those printouts are in the other
design, the Model 33's, shorter and wider than the book's, and some are heavily inked. So the newsletters'
prints are scaled and thinned to the book's before they are averaged, and the font takes nothing else from them.
Those three characters are therefore the Model 33's shapes fitted to Murray's proportions, not Murray's own.

## Teletype Fresh Ribbon

The Model 33's design as a fresh ribbon prints it: a monoline slab serif, with serifs on E, F, H, T and the
rest, and a plain zero. It is traced from two crisp printouts: a Teletype listing of an 8080 program reproduced
in *Dr. Dobb's Journal* (September 1976), and a photograph of a Model 33 printing a bulletin board's messages in
2019. The photograph is flattened first, line by line, with [`tools/flatten.py`](tools/flatten.py): see
[`scans/README.md`](scans/README.md).

It has only what those two printouts show: the capitals but Q, the digits, and `! # ( ) + , - / : ; = [ ]`.
`(`, `+`, `;` and `Y` are printed once each, so those four are the roughest. The rest of ASCII is not yet made.

## Teletype Light

The Model 33's design, the same as Teletype Fresh Ribbon's, printed light and sharp, with a slashed zero and
plain O. It is traced from the Teletype sessions reproduced in DEC's *TSS/8 Time-Sharing System User's Guide*
(1970): listings and runs of FORTRAN, BASIC, FOCAL and PAL-D programs, and Monitor commands, about 2,640 prints
on ten pages. It has the whole of ASCII 1963 as a Teletype prints it: every capital, the digits, ↑ and ←, and `!
" # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \ ]`. What the guide shows fewer than twice comes from three other
printouts, thinned to the guide's stroke and scaled to its capitals, as the newsletters' are for Teletype. The
code sheets printed by the `-ASCII` program in HP's *2000 Contributed Library* (vol. 1, August 1976), crisp but
small, give `% & < > @ [ \ ] ←`, `!` and the apostrophe; their `#` and `$` are clogged, so the guide's one `#`
serves, and the `$` comes from an 8080 listing in *Interface* (May 1976), and the apostrophe also from that and
R. W. Bemer's typed summary of the X3 committee's meeting of September 1966. Bemer's memo is in the other
design, Murray, so the apostrophe is a mixture of the two; the code sheets and *Interface* are in the Model
33's. The memo's and *Interface*'s Teletypes slash the letter O and print the zero plain, so those two aren't
taken from them. `#` is printed once, and `Q`, `;` and `?` four times each, so those are the roughest; `%` and
`@`, whose small counters nearly close at the code sheets' size, are heavy. Its period and comma are set halfway
between where the guide's Teletype prints them, raised (its period a tenth of the capitals' height above the
line, its comma's tail ending at it), and where HP's code sheets do, on the line (the comma's tail a little
below): their shapes are the guide's. The book's are lower still.

## All three fonts

- **Capitals only.** The Teletype has no lower case, and prints capitals for the lower-case codes; so does the
  font.
- **Arrows.** The Teletype's code is ASCII 1963's, with ↑ and ← where ASCII 1967 has `^` and `_`. Teletype and
  Teletype Light put them at both their own codes (U+2191, U+2190) and those. Teletype Light's ← is traced from
  HP's code sheets. No printout used for Teletype shows one clearly enough to trace, but a Model 33 test pattern,
  photographed with the two side by side, shows them one shape: so its ← is its own ↑ turned a quarter to the
  left, centred at half its capitals' height.
- **Not yet made.** No printout used for Teletype shows `@`, `[`, `\`, `]`, so that font
  has no glyph for them yet; Teletype Fresh Ribbon and Teletype Light lack those their sections list.
- **Levelled.** A Teletype prints each character a little above or below the line, by its place in the typebox
  or on the typewheel and by chance. The font sets the characters on one line, as the other revivals here do.

The files are `fonts/otf/Teletype-Regular.otf`, `TeletypeFreshRibbon-Regular.otf` and
`TeletypeLight-Regular.otf` (cubic outlines, unhinted), and the same names in `fonts/ttf/` (quadratic, hinted with
[ttfautohint](https://freetype.org/ttfautohint/)). Teletype is at version 1.001, and Teletype Fresh Ribbon and
Teletype Light at 1.000, given in `VERSIONS` in [`tools/build.py`](tools/build.py). The sources are described in
[`scans/README.md`](scans/README.md).

<!-- downloads -->
## Download

**Teletype**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/otf/Teletype-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/ttf/Teletype-Regular.ttf)  
![Teletype](specimen/fonts/Teletype-Regular.png)

**Teletype Fresh Ribbon**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/otf/TeletypeFreshRibbon-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/ttf/TeletypeFreshRibbon-Regular.ttf)  
![Teletype Fresh Ribbon](specimen/fonts/TeletypeFreshRibbon-Regular.png)

**Teletype Light**: [OTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/otf/TeletypeLight-Regular.otf) · [TTF](https://raw.githubusercontent.com/e-n-f/type-revivals/main/teletype/fonts/ttf/TeletypeLight-Regular.ttf)  
![Teletype Light](specimen/fonts/TeletypeLight-Regular.png)

<!-- /downloads -->
