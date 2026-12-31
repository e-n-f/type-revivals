# Scans

The sources for the Teletype revival, kept here so that the font can be rebuilt from it.

| Files | What they are | Used for |
|---|---|---|
| `basic-01.png` … `basic-13.png` | Screenshots of the Teletype listings and runs in John G. Kemeny and Thomas E. Kurtz, *BASIC Programming*, in grey | Every character but `!`, `&` and the apostrophe |
| `pcc-1972-10-p7.jpg`, `pcc-1972-10-p8.jpg` | *People's Computer Company* vol. 1 no. 1 (October 1972), pages 7 and 8: a random-number program and NUMBER, listings and runs | `!`, `&` and the apostrophe, which the book shows once or never |
| `pcc-1973-03-p2.jpg`, `-p11.jpg`, `-p12.jpg`, `-p20.jpg` | *People's Computer Company* vol. 1 no. 4 (March 1973), pages 2, 11, 12 and 20: Mugwump, PILOT 73's dialogues and Hurkle | The same |
| `pcc-1973-05-p5.jpg` | *People's Computer Company* vol. 1 no. 5 (May 1973), page 5: Reverse, listing and run | The same |
| `ddj-1976-03-p17.jpg` … `-p19.jpg` | *Dr. Dobb's Journal* vol. 1 no. 3 (March 1976), pages 17 to 19: a breakpoint routine for the 6502 | The same |
| `ddj-1976-08-p20.jpg`, `ddj-1976-08-p21.jpg` | *Dr. Dobb's Journal* vol. 1 no. 7 (August 1976), pages 20 and 21: a monitor for the 6502 | The same |

The screenshots are of the book's pages at various sizes, a character 38 to 46 px wide. The reader resamples each
so that its characters are 60 px apart, as in the other revivals' 600-dpi scans, and reads every line whose
characters are whole (not those cut off at a screenshot's edge). [`tools/sources.py`](../tools/sources.py) has
each line's text.

The printouts are a Teletype's: a character sits a little off its cell and its line, now and then far enough to
touch its neighbour or leave a gap ("EC HAIN"). The reader skips a word whose prints it can't match one to one,
and a few characters marked in the transcription (two printed over each other, two crossed by a pen stroke).

The newsletters' pages are crops of the Internet Archive's scans of the issues, in grey, a character 30 to 60 px
wide. Their printouts are other Teletypes', reproduced otherwise than the book's: their capitals are shorter and
wider (61 to 65 px by 47 to 53 at the book's pitch, where the book's are 69 by 44), and some were printed with
more ink. So the font takes from them only what the book shows once or never; each page's prints are
first thinned or thickened to the book's stroke and scaled to its capitals' height and width. Some of the
newsletters' Teletypes slashed the letter O and printed the digit 0 plain: theirs are read apart, as Ø and ◯,
and left out of the font. The August 1976 monitor's Teletype often prints its R with a broken leg, so its R's
aren't read.
