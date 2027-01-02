# Contributing

## Font versions

**Every change to a font file raises that font's version number.** The version is how anyone can
tell which build they have installed, and whether a file is newer than it.

- Raise the version of each font whose file changes, and only those fonts. In `metal-pal/`, the versions are
  in `VERSIONS` near the top of `tools/build.py`. Each revival keeps its own build script and version setting.
- Use three decimal places, adding 0.001 for each change (1.000, 1.001, 1.002, …). The build writes the
  version to both `head.fontRevision` and the name table's version string (name ID 5).
- Don't commit a font that you rebuilt without changing it: it differs only in its build timestamp. Restore it
  with `git checkout main -- <file>`.

`scripts/check_font_versions.py` checks this against a base revision (default `origin/main`):

```bash
python3 scripts/check_font_versions.py origin/main
```

It runs on every pull request that touches a `.otf` or `.ttf` file (`.github/workflows/font-versions.yml`).
It fails if a changed font's version isn't higher than the base's, if the two version fields disagree, or if a
font differs only in its timestamp.

### Installing a new version on a Mac

Raising the version isn't enough for Font Book to replace an installed font. If you open the new file straight
from the checkout, Font Book can report "Duplicate fonts" and disable **Install**, even though the version and
the outlines have changed. Install from a renamed copy instead, and Font Book offers to replace the old one:

```bash
cp cat-time/fonts/otf/CatTime-Bold.otf ~/Downloads/CatTime-Bold-1.017.otf
```

Nothing inside the font needs to change: the same file, byte for byte, is refused under its original name and
accepted as a renamed copy.

## Download links

Each family's README, and the top-level README, list every font with its download links and a one-line
specimen. After adding a font, or changing one's shapes, run

```bash
python3 scripts/font_links.py
```

to redraw the specimen lines (`<family>/specimen/fonts/`) and rewrite the lists between the
`<!-- downloads -->` markers. The links point to the files on `main`.
