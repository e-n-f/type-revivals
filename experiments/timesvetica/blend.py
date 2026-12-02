"""Timesvetica: Times and Helvetica blended halfway, by the New York blend's method (classic-mac/tools/sdfblend.py).

    python3 experiments/timesvetica/blend.py [A.otf B.otf] [--sheet] [--from=sheet-edited.png]

The fonts default to URW's Nimbus Roman and Nimbus Sans (urw-base35, metric clones of Times and Helvetica), read
from the system and not kept here. For each character, both glyphs are first brought to the same frame: across,
the two glyphs' upright stems moved to halfway between them (frame()), or, where they
have different numbers of stems, each ink box centred on the average of the two; up and down,
stretched piecewise so that each font's guide lines fall on the average of the two's: a capital's or a
figure's baseline and cap height, a lower-case letter's descender, baseline, x-height and ascender. Then, as in the New York blend, the second is registered onto the first by a thin-plate
spline through their matched ink edges, both are warped halfway to each other's shape, and their signed distance
fields averaged. Advances are the average of the two. The New York blend's fixes for its own glyphs are off, but for W and w,
made of two of the blended V and v, as New York's are. V v z are registered by their centerlines.

Writes specimen.png (here): the first font, the blend and the second, and the blend's alphabet; with --sheet,
sheet.png and sheet.json too: every character on a grid at 1 px an em unit, to be cleaned up by hand; with
--from=<an edited sheet>, specimen-edited.png, set from that sheet's glyphs instead of the blend's.
"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'classic-mac', 'tools'))
import sdfblend as S
from centerline import centerlines

EM = 1000                                   # em units (raster pixels) to the em, as sdfblend's
URW = '/usr/share/fonts/opentype/urw-base35'
FONTS = [os.path.join(URW, 'NimbusRoman-Regular.otf'), os.path.join(URW, 'NimbusSans-Regular.otf')]
CHARS = ('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
         + ''.join(chr(c) for c in range(0x21, 0x7F) if not chr(c).isalnum()))     # and the rest of ASCII
# off: the New York blend's fixes for its own glyphs, and its lower-case stem weighting
S.DOUBLED, S.APART, S.MERGE, S.COUNTERS, S.LIGHTER = {}, {}, {}, {}, {}
S.OWN, S.SIDES, S.STEM_THIN = '', 0, 0
S.ACROSS = 'keep'                           # the two glyphs are put in one frame here (frame())
BY_CENTERLINES = set('Vvz02345689')               # registered by their centerlines, not their edges: a hairline's two
                                            # edges, a few units apart, can't pair well with a thick stroke's (by
                                            # centerlines, A K M N X came out worse: their joins are built unalike; so did % & $ ? 7, and 1's stem came out thin)
DOUBLED = {'W': 'V', 'w': 'v'}              # made of two of the blended V and v, side by side (sdfblend.doubled()),
APART = 0.75                                # each narrowed, the second this much of one's width right of the first
                                            # (in both fonts, the W's halves are steeper than the V)
FIRST = set('7g')                           # blended as the first version was, which they came out better by: centred
                                            # on their ink boxes, by all five guide lines at once, by their edges
STEM = 0.3                                  # an upright run of ink this much of the glyph's height is a stem
if hasattr(S, 'THICKER'): S.THICKER = {}


def rasters(path):
    """{char: (ink, x0, y1, advance)} in em units: x0 the ink's left, y1 its top, from the origin, y up"""
    F = ImageFont.truetype(path, EM); out = {}
    for c in CHARS:
        W, H, ox, oy = 3 * EM, 2 * EM, EM, int(1.4 * EM)
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
        d.text((ox, oy), c, font=F, fill=255, anchor='ls')
        m = (np.asarray(im) > 127).astype(np.uint8)
        rows, cols = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
        r0, r1, c0, c1 = rows[0] - 4, rows[-1] + 5, cols[0] - 4, cols[-1] + 5
        out[c] = (m[r0:r1, c0:c1], c0 - ox, oy - r0, d.textlength(c, font=F))
    return out


def stems(g):
    """the centres (em units, across) of a glyph's upright stems: columns whose longest run of ink is STEM of the
    ink's height or more, side by side"""
    m, x0, y1, _ = g
    rows = np.nonzero(m.any(1))[0]; h = rows[-1] - rows[0] + 1
    longest = np.zeros(m.shape[1])
    for c in range(m.shape[1]):
        d = np.diff(np.r_[0, m[:, c].astype(np.int8), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
        if len(s): longest[c] = (e - s).max()
    cols = np.nonzero(longest >= STEM * h)[0]
    if not len(cols): return []
    groups = np.split(cols, np.nonzero(np.diff(cols) > 1)[0] + 1)
    return [x0 + g.mean() + 0.5 for g in groups]


def frame(A, B, c, t, ba, bb):
    """for each of the two glyphs, its map across (x -> p x + q) into the frame they are blended in: if both have as
    many stems, each glyph's stems moved (and with two or more, the glyph stretched) to halfway between the two's,
    so that stems blend with stems (B's and P's left stem, G's right, where Times's serifs reach past them and
    Helvetica's don't); else each ink box centred on the average of the two's"""
    lsb = (1 - t) * ba[0] + t * bb[0]; w = (1 - t) * (ba[2] - ba[0]) + t * (bb[2] - bb[0])
    centre = lsb + w / 2
    ca, cb = (ba[0] + ba[2]) / 2, (bb[0] + bb[2]) / 2
    sa, sb = stems(A[c]), stems(B[c])
    if not sa or len(sa) != len(sb):
        return (1.0, centre - ca), (1.0, centre - cb)
    sa = np.array(sa) + centre - ca; sb = np.array(sb) + centre - cb          # centred first, then the stems met
    target = (1 - t) * sa + t * sb
    def fit(s, q0):
        if len(s) == 1: return 1.0, q0 + target[0] - s[0]
        p, q = np.polyfit(s, target, 1)
        return float(p), float(p * q0 + q)
    return fit(sa, centre - ca), fit(sb, centre - cb)


def reframe(g, box, target, G, Gt, across=None):
    """g's ink moved across so that its ink box is centred on target's (its own width kept: stretched to a serifed
    letter's box, a sans's bare stem would come out as wide as its serifs), and stretched piecewise up and down from
    guide lines G to Gt"""
    m, x0, y1, adv = g
    a0, _, a1, _ = box; t0, t1 = target
    lines = sorted(zip(G, Gt))
    ys = np.array([l[0] for l in lines], float); yt = np.array([l[1] for l in lines], float)
    def y_to(y):    # Gt -> G, extended linearly beyond the outer lines
        return np.interp(y, yt, ys, left=None, right=None) + np.where(y < yt[0], (y - yt[0]) * (ys[1] - ys[0]) / (yt[1] - yt[0]), 0) \
               + np.where(y > yt[-1], (y - yt[-1]) * (ys[-1] - ys[-2]) / (yt[-1] - yt[-2]), 0)
    top = max(y1, float(np.max(np.interp([y1], ys, yt)))) + 60
    bottom = min(y1 - m.shape[0], float(np.min(np.interp([y1 - m.shape[0]], ys, yt)))) - 60
    p, q = across or (1.0, (t0 + t1) / 2 - (a0 + a1) / 2)   # x -> p x + q
    X0, Y1 = int(p * a0 + q) - 30, int(np.ceil(top))
    W, H = int(p * (a1 - a0)) + 61, int(np.ceil(top - bottom))
    X, Y = np.meshgrid(np.arange(W) + X0 + 0.5, Y1 - np.arange(H) - 0.5)
    src_x = (X - q) / p; src_y = y_to(Y)
    out = cv2.remap(m.astype(np.float32), (src_x - x0 - 0.5).astype(np.float32), (y1 - src_y - 0.5).astype(np.float32),
                    cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return (out > 0.5).astype(np.uint8), X0, Y1, adv


def arms(f):
    """a V's two arms, from its field: [(slope across per unit down, width across)], left arm first, from the runs
    of ink across its middle rows (where the two arms are apart); and the column of its point"""
    m = f > 0.5
    rows = np.nonzero(m.any(1))[0]; top, bottom = rows[0], rows[-1]
    point = np.nonzero(m[bottom])[0].mean()
    runs = [[], []]
    for r in range(int(top + 0.3 * (bottom - top)), int(top + 0.7 * (bottom - top))):
        d = np.diff(np.r_[0, m[r].astype(np.int8), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
        if len(s) != 2: continue
        for k in (0, 1): runs[k].append((r, (s[k] + e[k]) / 2, e[k] - s[k]))
    out = []
    for k in (0, 1):
        R = np.array(runs[k], float)
        out.append((float(np.polyfit(R[:, 0], R[:, 1], 1)[0]), float(np.median(R[:, 2]))))
    return out, point


def doubled(fv, target, apart):
    """sdfblend.doubled(), but each V narrowed with its arms kept as thick as the V's: narrowed across, an arm comes
    out steeper and thinner; each is thickened across back to the V's arm's thickness (across the stroke) at its new
    slope, the thick arm and the thin each by its own amount"""
    f, X0, Y1 = fv
    cols = np.nonzero((f > 0.5).any(0))[0]
    v0, v1 = cols[0] + X0, cols[-1] + 1 + X0
    a0, _, a1, _ = target
    s = (a1 - a0) / (1 + apart) / (v1 - v0)
    (sl, wl), (sr, wr), point = *arms(f)[0], arms(f)[1]
    def extra(slope, width):        # units a side, across, that the narrowed arm is thickened by
        thick = width / np.hypot(1, slope)                  # across the stroke
        need = thick * np.hypot(1, s * slope)               # across, at its new slope
        return max(0, int(round((need - s * width) / 2)))
    el, er = extra(sl, wl), extra(sr, wr)
    pad = max(el, er) + 2
    n = cv2.resize(f, (int(round(f.shape[1] * s)), f.shape[0]), interpolation=cv2.INTER_AREA)
    n = np.pad(n, ((0, 0), (pad, pad)))
    D = S.sdf(n > 0.5).astype(np.float32)
    Dl = cv2.dilate(D, np.ones((1, 2 * el + 1), np.uint8)); Dr = cv2.dilate(D, np.ones((1, 2 * er + 1), np.uint8))
    x = np.arange(n.shape[1]) - pad
    wR = np.clip((x - point * s) / 40 + 0.5, 0, 1)[None, :]     # the left arm's thickening left of the point
    n = np.clip(0.5 + (Dl * (1 - wR) + Dr * wR) / 2, 0, 1).astype(np.float32)
    Xn = v0 - (v0 - X0) * s - pad
    return S.doubled((n, Xn, Y1), target)


def blend(A, B, t=0.5):
    GA, GB = S.guides(A), S.guides(B)
    Gt = tuple((1 - t) * a + t * b for a, b in zip(GA, GB))
    out = {}
    for c in CHARS:
        ba, bb = S.box(*A[c][:3]), S.box(*B[c][:3])
        lsb = (1 - t) * ba[0] + t * bb[0]; w = (1 - t) * (ba[2] - ba[0]) + t * (bb[2] - bb[0])
        adv = (1 - t) * A[c][3] + t * B[c][3]
        fa, fb = (None, None) if c in FIRST else frame(A, B, c, t, ba, bb)
        # up and down, by the guide lines the glyph keeps to: a capital or a figure by the baseline and the cap
        # height, a lower-case letter by the descender, baseline, x-height and ascender. (All five at once, where
        # one font's ascender is as tall as its capitals (Helvetica's) and the other's isn't (Times's), the few
        # units between them are stretched to nothing and the round capitals' overshoot above the cap height
        # thrown up into a point)
        keep = [0, 1, 3, 4] if c.islower() else [0, 2]
        ga, gb, gt = ([g[i] for i in keep] for g in (GA, GB, Gt))
        if c in FIRST:
            ga, gb, gt = GA, GB, Gt
        elif c.isdigit():   # a figure by the baseline and the figures' height (the top of 7): Times's figures stand
                            # a little above its capitals, Helvetica's a little below
            fa_, fb_ = S.box(*A['7'][:3])[3], S.box(*B['7'][:3])[3]
            ga, gb, gt = [GA[0], fa_], [GB[0], fb_], [Gt[0], (1 - t) * fa_ + t * fb_]
        elif not c.isalnum():   # a sign by its own ink box, top and bottom: signs keep to no guide lines, and the
                                # two fonts set theirs differently (Times's < > stand higher and taller)
            ga, gb = [ba[1], ba[3]], [bb[1], bb[3]]
            gt = [(1 - t) * ba[1] + t * bb[1], (1 - t) * ba[3] + t * bb[3]]
        a = reframe(A[c], ba, (lsb, lsb + w), ga, gt, fa); b = reframe(B[c], bb, (lsb, lsb + w), gb, gt, fb)
        a = (a[0], a[1], a[2], adv); b = (b[0], b[1], b[2], adv)
        if c in DOUBLED and DOUBLED[c] in out:
            f, X0, Y1 = doubled(out[DOUBLED[c]][:3], (lsb, 0, lsb + w, 0), APART)
            out[c] = (f, X0, Y1, adv); continue
        S.CHAR = c; S.MORPH = True
        S.ACROSS = False if c in FIRST else 'keep'
        if c in BY_CENTERLINES and c not in FIRST:
            S.BY_EDGES = False; cl = (centerlines(*a[:3]), centerlines(*b[:3]))
        else:
            S.BY_EDGES = True; cl = ('edges',)
        f, X0, Y1 = S.blend_glyph(a, b, t, 0.0, cl=cl, G=(Gt, Gt), by_guides=True)
        out[c] = (f, X0, Y1, adv)
    return out


def setline(glyphs, text, scale):
    """text set from {char: (field, x0, y1, adv)} (em units), at scale px to the em unit: an ink image"""
    asc, desc = int(1.0 * EM), int(0.3 * EM)
    width = int(sum(glyphs[c][3] if c in glyphs else 0.28 * EM for c in text)) + EM
    canvas = np.zeros((asc + desc, width), np.float32); x = 200
    for c in text:
        if c not in glyphs: x += 0.28 * EM; continue
        f, X0, Y1, adv = glyphs[c]
        cx, cy = int(round(x + X0)), asc - Y1
        h, w = f.shape
        y0c, x0c = max(cy, 0), max(cx, 0)
        canvas[y0c:cy + h, x0c:cx + w] = np.maximum(canvas[y0c:cy + h, x0c:cx + w], f[y0c - cy:, x0c - cx:][:canvas.shape[0] - y0c])
        x += adv
    im = (255 - 255 * np.clip(canvas, 0, 1)).astype(np.uint8)
    return Image.fromarray(im).resize((int(width * scale), int((asc + desc) * scale)), Image.LANCZOS)


COLS, CELL_W, CELL_H, BASE = 12, 1300, 1500, 1100    # the sheet: cells (em units, 1 px each) and the baseline in each
GUIDE = 225                                           # grey of the guide lines (lighter than half: not ink)


def sheet(glyphs, path):
    """every glyph on a grid at 1 px an em unit, its field's grey as the ink, to be cleaned up by hand; with faint
    lines (the baseline, the x-height, the cap height, the advance's two ends) and a json of where each is:
    {char: dict(origin=[x, y] (px, y down), advance)}"""
    import json
    chars = [c for c in CHARS if c in glyphs]
    rows = (len(chars) + COLS - 1) // COLS
    im = np.full((rows * CELL_H, COLS * CELL_W), 255, np.uint8)
    where = {}
    for i, c in enumerate(chars):
        f, X0, Y1, adv = glyphs[c]
        ox, oy = (i % COLS) * CELL_W + (CELL_W - int(adv)) // 2, (i // COLS) * CELL_H + BASE
        cell = im[(i // COLS) * CELL_H:(i // COLS + 1) * CELL_H, (i % COLS) * CELL_W:(i % COLS + 1) * CELL_W]
        for y in (oy, oy - XH, oy - CAP):
            im[y, (i % COLS) * CELL_W + 20:(i % COLS + 1) * CELL_W - 20] = GUIDE
        for x in (ox, ox + int(round(adv))):
            im[(i // COLS) * CELL_H + 60:(i // COLS + 1) * CELL_H - 60, x] = GUIDE
        r, k = np.nonzero(f.max(1) > 0.01)[0], np.nonzero(f.max(0) > 0.01)[0]     # the field trimmed to its ink
        f = f[r[0]:r[-1] + 1, k[0]:k[-1] + 1]
        x0, y0 = ox + X0 + k[0], oy - Y1 + r[0]
        h, w = f.shape
        sub = im[y0:y0 + h, x0:x0 + w]
        sub[:] = np.minimum(sub, (255 * (1 - np.clip(f, 0, 1))).astype(np.uint8))
        where[c] = dict(origin=[ox, oy], advance=round(float(adv), 1))
    Image.fromarray(im).save(path, optimize=True)
    json.dump(dict(units_per_em=EM, cell=[CELL_W, CELL_H], columns=COLS, glyphs=where), open(path[:-4] + '.json', 'w'),
              ensure_ascii=False, indent=1)


def from_sheet(path):
    """{char: (field, x0, y1, adv)} read back from a sheet (sheet()), edited or not: each cell's grey, as ink (the
    guide lines, lighter than half, aren't), placed by sheet.json"""
    import json
    Image.MAX_IMAGE_PIXELS = None
    J = json.load(open(os.path.join(HERE, 'sheet.json')))
    im = 1 - np.asarray(Image.open(path).convert('L'), np.float32) / 255
    cw, ch, cols = J['cell'][0], J['cell'][1], J['columns']
    out = {}
    for i, (c, g) in enumerate(J['glyphs'].items()):
        x0, y0 = (i % cols) * cw, (i // cols) * ch
        f = im[y0:y0 + ch, x0:x0 + cw].copy()
        f[f < 0.25] = 0                             # the guide lines (0.12) and the JPEG's noise in the paper, off
        ox, oy = g['origin']
        out[c] = (f, x0 - ox, oy - y0, g['advance'])
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    paths = args[:2] if len(args) > 1 else FONTS
    A, B = rasters(paths[0]), rasters(paths[1])
    edited = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--from=')), None)
    G = from_sheet(edited) if edited else blend(A, B)
    GA, GB = S.guides(A), S.guides(B)
    XH, CAP = int(round((GA[1] + GB[1]) / 2)), int(round((GA[2] + GB[2]) / 2))
    if '--sheet' in sys.argv:
        sheet(G, os.path.join(HERE, 'sheet.png'))
    lines = ['Hamburgefonstiv Rag', 'ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', 'abcdefghijklm', 'nopqrstuvwxyz', '0123456789 &@#$%?!']
    size = 120                                  # px to the em
    L = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    rows = []
    for label, path in ((os.path.basename(paths[0]), paths[0]), ('edited by hand' if edited else 'blended halfway', None),
                        (os.path.basename(paths[1]), paths[1])):
        if path: F = ImageFont.truetype(path, size); im = Image.new('L', (int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(lines[0], font=F)) + 60, int(size * 1.3)), 255); ImageDraw.Draw(im).text((24, size), lines[0], font=F, fill=0, anchor='ls')
        else: im = setline(G, lines[0], size / EM)
        rows.append((label, im))
    for l in lines[1:]: rows.append(('', setline(G, l, size / EM)))
    W = max(im.width for _, im in rows) + 20
    sheet = Image.new('L', (W, sum(im.height + (30 if lab else 0) for lab, im in rows) + 20), 255); y = 10
    d = ImageDraw.Draw(sheet)
    for lab, im in rows:
        if lab: d.text((12, y), lab, font=L, fill=110); y += 30
        sheet.paste(im, (0, y)); y += im.height
    sheet.save(os.path.join(HERE, 'specimen-edited.png' if edited else 'specimen.png'), optimize=True)
