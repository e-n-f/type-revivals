# Scans

The sources for the Teletype revivals, kept here so that the fonts can be rebuilt from them.

They show two type designs, described in [the main README](../README.md#the-two-designs). *BASIC Programming* and
Bemer's memo are in Murray, the Model 28 and 35 typebox's design; all the others are in the Model 33 typewheel's.

| Files | What they are | Used for |
|---|---|---|
| `basic-01.png` … `basic-13.png` | Screenshots of the Teletype listings and runs in John G. Kemeny and Thomas E. Kurtz, *BASIC Programming*, in grey | Every character but `!`, `&` and the apostrophe |
| `pcc-1972-10-p7.jpg`, `pcc-1972-10-p8.jpg` | *People's Computer Company* vol. 1 no. 1 (October 1972), pages 7 and 8: a random-number program and NUMBER, listings and runs | `!`, `&` and the apostrophe, which the book shows once or never |
| `pcc-1973-03-p2.jpg`, `-p11.jpg`, `-p12.jpg`, `-p20.jpg` | *People's Computer Company* vol. 1 no. 4 (March 1973), pages 2, 11, 12 and 20: Mugwump, PILOT 73's dialogues and Hurkle | The same |
| `pcc-1973-05-p5.jpg` | *People's Computer Company* vol. 1 no. 5 (May 1973), page 5: Reverse, listing and run | The same |
| `ddj-1976-03-p17.jpg` … `-p19.jpg` | *Dr. Dobb's Journal* vol. 1 no. 3 (March 1976), pages 17 to 19: a breakpoint routine for the 6502 | The same |
| `ddj-1976-08-p20.jpg`, `ddj-1976-08-p21.jpg` | *Dr. Dobb's Journal* vol. 1 no. 7 (August 1976), pages 20 and 21: a monitor for the 6502 | The same |
| `ddj-1976-09-p28.jpg` | *Dr. Dobb's Journal* vol. 1 no. 8 (September 1976), page 28: an 8080 program's assembled bytes and its source | Teletype Fresh Ribbon |
| `tss8-p0033.jpg` … `tss8-p0079.jpg` | DEC, *TSS/8 Time-Sharing System User's Guide* (1970), from the Internet Archive's page images (numbered as the files are, 0033 to 0079): the Teletype sessions, cropped | Teletype Light |
| `bemer-1966-09.jpg` | R. W. Bemer's typed summary of the X3 meeting of 13 September 1966 (Smithsonian National Museum of American History, NMAH 310/6), from the Internet Archive | Teletype Light's apostrophe |
| `interface-1976-05-p25.jpg`, `-p26.jpg` | *Interface* (Southern California Computer Society) vol. 1 no. 6 (May 1976), pages 25 and 26: an 8080 assembler listing | Teletype Light's `$` and apostrophe |
| `hp2000-p0016.png` … `-p0018.png` | Hewlett-Packard, *2000 Contributed Library*, vol. 1 (August 1976), page images 0016 to 0018 from bitsavers at the Internet Archive: the `-ASCII` program's code sheets, cropped | Teletype Light's `% & < > @ [ \ ] ←`, `!` and apostrophe |
| `asr33-photo.jpg` | A photograph of a Teletype Model 33 printing a bulletin board's messages, February 2019 (its printout names /u/inguz on Reddit) | Teletype Fresh Ribbon, by way of the next |
| `asr33-photo-flat.png` | Its lines, flattened by [`tools/flatten.py`](../tools/flatten.py) | Teletype Fresh Ribbon |

The screenshots are of the book's pages at various sizes, a character 38 to 46 px wide. The reader resamples each
so that its characters are 60 px apart, as in the other revivals' 600-dpi scans, and reads every line whose
characters are whole (not those cut off at a screenshot's edge). [`tools/sources.py`](../tools/sources.py) has
each line's text.

The printouts are a Teletype's: a character sits a little off its cell and its line, now and then far enough to
touch its neighbour or leave a gap ("EC HAIN"). The reader skips a word whose prints it can't match one to one,
and a few characters marked in the transcription (two printed over each other, two crossed by a pen stroke).

The newsletters' pages are crops of the Internet Archive's scans of the issues, in grey, a character 30 to 60 px
wide. Their printouts are in the Model 33's design, not the book's: their `3` has a round top, their `6` and `9`
no loop, and their capitals are shorter and wider (61 to 65 px by 47 to 53 at the book's pitch, where the book's
are 69 by 44), and some were printed with more ink. So the font takes from them only what the book shows once or
never; each page's prints are first thinned or thickened to the book's stroke and scaled to its capitals' height
and width. Some of the newsletters' Teletypes slashed the letter O and printed the digit 0 plain: theirs are
read apart, as Ø and ◯, and left out of the font. The August 1976 monitor's Teletype often prints its R with a
broken leg, so its R's aren't read.

## Teletype Fresh Ribbon's sources

*Dr. Dobb's Journal*'s page is a crop of the Internet Archive's scan, in grey, a character 30.5 px wide. Its
Teletype's print is light and sharp: the Model 33's design, with a plain zero. Only its left column (the
addresses and bytes) and its right column's Teletype lines are read; each line of the right column is read
alone, short of the asterisks, arrows and braces drawn beside them, and three H's touched by the drawn marks are
skipped.

The photograph is of the paper where it curves over the platen. [`tools/flatten.py`](../tools/flatten.py)
straightens each line, takes out its lean (the letters lean more at the photograph's left), scales it to 60 px
characters, and stretches it up and down so its capitals are as tall as the journal's (the photograph squashes
the lines the more the further up the paper they are, a capital 31 px tall at the top and 58 at the bottom, at
the same pitch). It reads the 18 lines nearest the camera; those further up, which would be stretched more than
1.6 times, the line half behind the paper bail, the faint line below it, and the rows of dashes are left out.
The row of equals signs, which has no capital to find its baseline by, is given the other lines' baseline. The
journal's and the photograph's strokes agree: their capitals' stems are 10 to 11 px wide at the 60 px pitch.

## Teletype Light's sources

The TSS/8 guide's pages are the Internet Archive's page images, a character 50.5 px wide, cropped to their
Teletype sessions; each crop's corner in its page image is in [`tools/sources.py`](../tools/sources.py). Its
Teletype prints the Model 33's design lightly, with a slashed zero and plain O. The sessions' blocks are read
one by one; statement labels and comment letters standing alone in their columns are left out, as is one pair of
INPUT and OUTPUT lines the reader can't find apart.

Bemer's memo is the Internet Archive's scan of the page, in grey, a character 28.4 px wide. Its Teletype prints
the book's design, Murray, not the guide's (its `3` has a flat top, and its `6` is looped), with the letter O
slashed and the zero plain. Each paragraph is read as a block, and a few characters marked in the transcription
are skipped (an M underlined by hand, a T, an E, an S and a T with pen marks across them, and a comma under a
pen stroke). The title line, under a hand-drawn brace, is left out.

*Interface*'s pages are the Internet Archive's scans, a character 60 px wide. Their Teletype prints the guide's
design more heavily, with the O slashed as well. Each line is read in its own box, with its fields at the
listing's columns (0, 5, 14, 22 and 38), and the lines of a lone semicolon are left out.

HP's code sheets are the Internet Archive's page images, in black and white, a character 29.2 px wide. Their
Teletype prints the guide's design with its slashed zero and plain O. Each sheet's column of characters and its
labels (`CTRL [  W.O. PARITY`, `%  W. PARITY` and so on) is read as a block; the overstruck bit patterns beside
them are left out, as are one line with a speck beside it and one read short. Their `#` and `$` are skipped.

All three are used as the newsletters are for Teletype: each page's prints thinned to the guide's stroke and scaled to
its capitals, and only for what the guide shows fewer than twice. The memo's and Interface's slashed O and plain
zero are read apart, as Ø and ◯, and left out.
