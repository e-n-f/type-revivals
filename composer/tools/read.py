"""Every character of every source line, cut out and matched to its text: build/occ-<Face>.pkl.

    python3 tools/read.py [Face ...]

For each block (sources.py), the lines of type are the bands of rows with ink, split at the emptiest rows
between them. Each line's ink is cut into connected components, and the components that overlap across (along
the type's slant) are one character: an i and its dot, a colon's two dots, a fraction's three pieces. A line
whose characters are as many as its text's (less spaces) is matched to it in order; one that isn't is reported
and left out.
"""
import os, sys, pickle
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
from sources import FACES

Image.MAX_IMAGE_PIXELS = None
MINAREA = 12                # scan pixels: a smaller component is dust
_scans = {}


def ink(name):
    """the scan as ink, 0 (paper) to 1 (black)"""
    if name not in _scans:
        g = np.asarray(Image.open(os.path.join(ROOT, 'scans', name)).convert('L'), np.float32) / 255
        paper, dark = np.percentile(g, 90), np.percentile(g, 0.2)
        _scans[name] = np.clip((paper - g) / (paper - dark), 0, 1)
    return _scans[name]


def baselines(comps, n, height):
    """the n baselines of a block's lines, evenly spaced: fitted to its components' bottoms. Set solid, a
    paragraph's lines touch (a descender on an ascender), so they can't be told apart by empty rows between"""
    bottoms = np.array([c['y'] + c['h'] for c in comps if c['h'] > 0.3 * height], float)
    best = None
    for pitch in np.arange(0.8 * height, 2.5 * height, 0.25):
        for first in np.arange(bottoms.min() - 2, bottoms.min() + pitch, 0.5):
            k = np.round((bottoms - first) / pitch)
            err = np.abs(bottoms - (first + k * pitch))
            err[(k < 0) | (k > n - 1)] = 6             # ink beyond the first or last line: the fit is wrong
            score = np.minimum(err, 6).sum()
            if best is None or score < best[0]: best = (score, first, pitch)
    _, first, pitch = best
    return [first + k * pitch for k in range(n)], pitch


def bands(m, n):
    """the n lines of a block's ink m (rows): split at the n - 1 emptiest stretches between them"""
    rows = m.sum(1).astype(float)
    on = rows > 0.02 * rows.max()
    runs, r = [], 0
    while r < len(on):
        if on[r]:
            s = r
            while r < len(on) and on[r]: r += 1
            runs.append([s, r])
        r += 1
    # merge runs separated by small gaps (an i's dot, an accent) until there are n
    while len(runs) > n:
        gaps = [runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)]
        i = int(np.argmin(gaps)); runs[i:i + 2] = [[runs[i][0], runs[i + 1][1]]]
    return runs


def groups(comps, slant):
    """the components that overlap across, along the slant, by a third of the narrower: one character each"""
    def span(c):
        mid = c['x'] + c['w'] / 2 - (c['base'] - (c['y'] + c['h'] / 2)) * slant      # upright
        return mid - c['w'] / 2, mid + c['w'] / 2
    S = [span(c) for c in comps]
    par = list(range(len(comps)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(comps)):
        for j in range(i + 1, len(comps)):
            a, b = S[i], S[j]
            if min(a[1], b[1]) - max(a[0], b[0]) > min(a[1] - a[0], b[1] - b[0]) / 3: par[f(i)] = f(j)
    out = {}
    for i, c in enumerate(comps): out.setdefault(f(i), []).append(i)
    return sorted(out.values(), key=lambda G: min(S[i][0] for i in G))


def read_face(face):
    size, slant, blocks = FACES[face]
    occ, report = [], []
    for bi, (name, (x0, y0, x1, y1), texts, *at) in enumerate(blocks):
        bsize = at[0] if at else size
        I = ink(name)[y0:y1, x0:x1]
        m = (I > 0.5).astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
        allc = [dict(i=i, x=st[i][0], y=st[i][1], w=st[i][2], h=st[i][3], cy=cen[i][1]) for i in range(1, n)
                if st[i][4] >= MINAREA]
        height = np.percentile([c['h'] for c in allc], 90)          # about a capital's or an ascender's height
        bases, pitch = baselines(allc, len(texts), height)
        for li, (base, text) in enumerate(zip(bases, texts)):
            # a component is on the line whose baseline is from 0.25 pitch below its centre to 0.75 above
            comps = [dict(c, base=base) for c in allc if base - 0.75 * pitch <= c['cy'] < base + 0.25 * pitch]
            # the line's own baseline, which the scan's slight tilt slopes: a line through the bottoms of the
            # components that sit on it (those within a few pixels of the line's, descenders and dots left out)
            X = np.array([c['x'] + c['w'] / 2 for c in comps], float); Yb = np.array([c['y'] + c['h'] for c in comps], float)
            keep = np.abs(Yb - np.median(Yb)) < 6
            for _ in range(3):
                slope, icpt = np.polyfit(X[keep], Yb[keep], 1)
                keep = np.abs(Yb - (slope * X + icpt)) < 3
            baseline = lambda x: slope * x + icpt
            G = groups(comps, slant)
            chars = text.replace(' ', '')
            if len(G) != len(chars):
                report.append(f'block {bi} line {li}: {len(G)} characters, not {len(chars)}: {text}'); continue
            # which characters begin a word (the one before them is a space)
            starts, k = [], 0
            for w in text.split(' '):
                starts += [True] + [False] * (len(w) - 1)
            for ch, g, start in zip(chars, G, starts):
                cs = [comps[i] for i in g]
                gx0 = min(c['x'] for c in cs); gy0 = min(c['y'] for c in cs)
                gx1 = max(c['x'] + c['w'] for c in cs); gy1 = max(c['y'] + c['h'] for c in cs)
                pad = 4
                cx0, cy0 = max(gx0 - pad, 0), max(gy0 - pad, 0)
                cx1, cy1 = min(gx1 + pad, m.shape[1]), min(gy1 + pad, m.shape[0])
                mask = np.isin(lab[cy0:cy1, cx0:cx1], [c['i'] for c in cs]).astype(np.uint8)
                mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
                crop = I[cy0:cy1, cx0:cx1] * mask
                occ.append(dict(char=ch, ink=crop, X0=cx0 + x0, Y0=cy0 + y0, x0=gx0 + x0, x1=gx1 + x0,
                                base=float(baseline((gx0 + gx1) / 2)) + y0, block=bi, line=li, start=start, scan=name, size=bsize))
    return occ, report


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    for face in [a for a in sys.argv[1:] if a in FACES] or list(FACES):
        occ, report = read_face(face)
        pickle.dump(occ, open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'wb'))
        chars = sorted(set(o['char'] for o in occ))
        print(f'{face}: {len(occ)} characters read, {len(chars)} different')
        for r in report: print('  ', r)
