"""Fixed HD: X11's Fixed 6x13, recreated as outlines by the classic Mac fonts' tools (classic-mac/tools), with
these settings for them (imported by build.py and specimen.py here).

As for those fonts, each character is traced from an AI upscaling of bitmap-upscaling's 6-times sheet of the
bitmap (scans/fixed-upscaled.png, placed by scans/fixed-glyphs.json), thickened to the bitmap's ink, and set on
the bitmap's own metrics, read from bitmap-upscaling's TrueType conversion of it (scans/6x13-ISO8859-1-Fixed.ttf,
a square of outline a pixel). The VT100 line-drawing characters at 0x00-0x1F are put at their Unicode places;
the box-drawing ones, the scan lines and the shaded block are made of the bitmap's own pixels, square, so that
they meet their neighbours, as they must.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOT, '..', 'classic-mac', 'tools'))
import bitmap, build as B

bitmap.ROOT = B.ROOT = ROOT
bitmap.DFONT['fixed'] = '6x13-ISO8859-1-Fixed.ttf'; bitmap.OUTLINE_PX['fixed'] = 100
B.VERSIONS = {'fixed': '1.000'}
B.SIZE = {'fixed': 13}                  # X11's pixel size: the em, 13 px, the ascender (11) and descender (2)
B.NAMES = {'fixed': 'Fixed HD'}
B.ORIGINAL = {'fixed': ('Fixed', 'the X Window System', 'public domain')}
B.DESCRIPTION = {'fixed': 'A high-resolution recreation of the X Window System\'s bitmap font Fixed 6x13, on its '
                          'metrics: set at 13 px, its advances fall on the bitmap\'s pixels.'}
B.MONO = {'fixed': 6}
B.LIGHTEN = {'fixed': -2}
B.REACCENT = {}
B.CLOSE = {}
# the sheet's control codes, where X11's Fixed has the VT100's line-drawing set, and their Unicode places (0x00,
# a dotted box, is X11's sign of a character the font hasn't, and isn't kept; 0x0A, VT, isn't on the sheet)
LINES = {'<01>': 0x25C6, '<02>': 0x2592, '<03>': 0x2409, '<04>': 0x240C, '<05>': 0x240D, '<06>': 0x240A,
         '<07>': 0xB0, '<08>': 0xB1, '<09>': 0x2424, '<0B>': 0x2518, '<0C>': 0x2510, '<0D>': 0x250C,
         '<0E>': 0x2514, '<0F>': 0x253C, '<10>': 0x23BA, '<11>': 0x23BB, '<12>': 0x2500, '<13>': 0x23BC,
         '<14>': 0x23BD, '<15>': 0x251C, '<16>': 0x2524, '<17>': 0x2534, '<18>': 0x252C, '<19>': 0x2502,
         '<1A>': 0x2264, '<1B>': 0x2265, '<1C>': 0x3C0, '<1D>': 0x2260, '<1E>': 0xA3, '<1F>': 0xB7}
B.CODES = {'fixed': LINES}
B.MOVED = {'fixed': ''.join(chr(int(k[1:3], 16)) for k in LINES)}     # the bitmap's own places for them
B.ALSO_IN = {}
B.SKIP = {'fixed': ['<00>']}
# made of the bitmap's pixels, not traced: the shaded block, the box-drawing characters and the scan lines
PIXELS = ['<02>'] + [f'<{c:02X}>' for c in range(0x0B, 0x1A)]


def pixels(g):
    """a bitmap glyph's pixels as outlines (font units): each row's runs, merged with the runs below them that
    are the same, as rectangles, drawn clockwise"""
    rects, open_ = [], {}
    rows = list(g['bits']) + [[0] * g['w']]
    for r, row in enumerate(rows):
        runs, c = set(), 0
        while c < len(row):
            if row[c]:
                s = c
                while c < len(row) and row[c]: c += 1
                runs.add((s, c))
            c += 1
        for run in list(open_):
            if run not in runs: rects.append((run, open_.pop(run), r))
        for run in runs:
            open_.setdefault(run, r)
    out = []
    for (x0, x1), r0, r1 in rects:
        X0, X1 = (g['x'] + x0) * B.PX, (g['x'] + x1) * B.PX
        Yt, Yb = (g['y'] - r0) * B.PX, (g['y'] - r1) * B.PX
        out.append([('L', (X0, Yb), (X0, Yt)), ('L', (X0, Yt), (X1, Yt)), ('L', (X1, Yt), (X1, Yb)),
                    ('L', (X1, Yb), (X0, Yb))])
    return out



# Fixed's dots (the period's, the colon's, the semicolon's) are crosses of five pixels, 3 across, which read as
# round dots; upscaled, they came out four-pointed stars. Each is a round dot of the cross's ink (5 px square),
# at its centre, in place of what was traced there
ROUND = '.:;'


def round_dots(contours, g):
    """the glyph's traced contours, with each dot of the bitmap g that is a cross of five pixels drawn round"""
    import numpy as np, cv2
    plus = [[0, 1, 0], [1, 1, 1], [0, 1, 0]]
    n, lab, st, _ = cv2.connectedComponentsWithStats(g['bits'].astype(np.uint8), connectivity=4)
    out = list(contours)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if (w, h, a) != (3, 3, 5) or (lab[y:y + 3, x:x + 3] == i).astype(int).tolist() != plus: continue
        cx, cy = (g['x'] + x + 1.5) * B.PX, (g['y'] - y - 1.5) * B.PX
        def inside(c):
            xs = [p[0] for s in c for p in s[1:]]; ys = [p[1] for s in c for p in s[1:]]
            mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            return abs(mx - cx) < 2 * B.PX and abs(my - cy) < 2 * B.PX
        out = [c for c in out if not inside(c)]
        r = (5 / np.pi) ** 0.5 * B.PX; k = 0.5523 * r
        T, R_, Bm, L = (cx, cy + r), (cx + r, cy), (cx, cy - r), (cx - r, cy)
        out.append([('C', T, (cx + k, cy + r), (cx + r, cy + k), R_), ('C', R_, (cx + r, cy - k), (cx + k, cy - r), Bm),
                    ('C', Bm, (cx - k, cy - r), (cx - r, cy - k), L), ('C', L, (cx - r, cy + k), (cx - k, cy + r), T)])
    return out
