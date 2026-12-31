# Scans

The source for the Teletype revival, kept here so that the font can be rebuilt from it.

| Files | What they are | Used for |
|---|---|---|
| `basic-01.png` … `basic-13.png` | Screenshots of the Teletype listings and runs in John G. Kemeny and Thomas E. Kurtz, *BASIC Programming*, in grey | Every character of the font |

The screenshots are of the book's pages at various sizes, a character 38 to 46 px wide. The reader resamples each
so that its characters are 60 px apart, as in the other revivals' 600-dpi scans, and reads every line whose
characters are whole (not those cut off at a screenshot's edge). [`tools/sources.py`](../tools/sources.py) has
each line's text.

The printouts are a Teletype's: a character sits a little off its cell and its line, now and then far enough to
touch its neighbour or leave a gap ("EC HAIN"). The reader skips a word whose prints it can't match one to one,
and a few characters marked in the transcription (two printed over each other, two crossed by a pen stroke).
