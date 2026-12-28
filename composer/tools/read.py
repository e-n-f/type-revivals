"""Every character of every source line, cut out and matched to its text: build/occ-<Face>.pkl.

    python3 tools/read.py [Face ...]

For each block (sources.py), the lines of type are the bands of rows with ink, split at the emptiest rows
between them. Each line's ink is cut into connected components, and the components that overlap across (along
the type's slant) are one character: an i and its dot, a colon's two dots, a fraction's three pieces. A line
whose characters are as many as its text's (less spaces) is matched to it in order; one that isn't is reported
and left out.
"""
import os, sys, pickle, json, glob
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
from sources import FACES, CHARSET, COPPERPLATE

Image.MAX_IMAGE_PIXELS = None
MINAREA = 12                # scan pixels: a smaller component is dust
_scans = {}


def ink(name):
    """the scan as ink, 0 (paper) to 1 (black)"""
    if name not in _scans:
        if len(_scans) >= 3: _scans.pop(next(iter(_scans)))      # a page is 135 MB: keep only the last few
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


# characters that print in more than one piece, which may be read as several groups
MULTI = set('ij!?:;=%½¼¾‡‖§¶#÷"') | {chr(0xE000 + i) for i in range(10)}
# every character of the character sets
MULTI_SIGNS = set(''.join(CHARSET + COPPERPLATE))


def lines_of(name, box, texts, slant):
    """each line of a block: (its components, its groups of them, its baseline as a function of x), and the
    block's labels and crop"""
    x0, y0, x1, y1 = box
    I = ink(name)[y0:y1, x0:x1]
    m = (I > 0.5).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    allc = [dict(i=i, x=st[i][0], y=st[i][1], w=st[i][2], h=st[i][3], cy=cen[i][1]) for i in range(1, n)
            if st[i][4] >= MINAREA]
    height = np.percentile([c['h'] for c in allc], 90)          # about a capital's or an ascender's height
    bases, pitch = baselines(allc, len(texts), height)
    out = []
    for base in bases:
        # a component is on the line whose baseline is from 0.25 pitch below its centre to 0.75 above
        comps = [dict(c, base=base) for c in allc if base - 0.75 * pitch <= c['cy'] < base + 0.25 * pitch]
        # the line's own baseline, which the scan's slight tilt slopes: a line through the bottoms of the
        # components that sit on it (those within a few pixels of the line's, descenders and dots left out)
        X = np.array([c['x'] + c['w'] / 2 for c in comps], float); Yb = np.array([c['y'] + c['h'] for c in comps], float)
        slope, icpt = 0.0, float(np.median(Yb)) if len(Yb) else base
        keep = np.abs(Yb - icpt) < 6
        for _ in range(3):
            if keep.sum() < 3: break
            slope, icpt = np.polyfit(X[keep], Yb[keep], 1)
            keep = np.abs(Yb - (slope * X + icpt)) < 3
        out.append((comps, groups(comps, slant) if comps else [], (lambda s, i: lambda x: s * x + i)(slope, icpt)))
    return out, I, lab


def align(G, comps, chars, E, size, V={}, identity=False):
    """match a line's groups of components to its characters when they aren't as many: a character may take
    several groups (one that prints in pieces, or whose pieces don't overlap enough), and a group may be two
    characters (letters that touch in print: such a group is read as neither), and a group may be none. E: {char: ink width, scan
    pixels per point}; V: {char: the height of its ink's middle above the baseline, the same} (a comma and an
    apostrophe are as wide, but not as high). Returns [(char, group indices or None)], and the cost, or None;
    with identity, as many groups as characters, the cost of taking them one for one"""
    W = [(min(comps[i]['x'] for i in g), max(comps[i]['x'] + comps[i]['w'] for i in g)) for g in G]
    def vmid(gs):
        cs = [comps[i] for g in gs for i in g]
        return (cs[0]['base'] - (min(c['y'] for c in cs) + max(c['y'] + c['h'] for c in cs)) / 2) / size
    def vcost(gs, c):
        return ((vmid(gs) - V[c]) / 1.0) ** 2 if c in V else 0.0
    med = np.median(list(E.values())) if E else 5.0
    def wcost(w, cs):
        e = sum(E.get(c, med) for c in cs) * size
        known = all(c in E for c in cs)
        return ((w - e) / (0.12 * e + 3)) ** 2 if known else 0.5
    nG, nC = len(G), len(chars)
    if identity:
        return None, float(sum(wcost(W[i][1] - W[i][0], [c]) + vcost(G[i:i + 1], c) for i, c in enumerate(chars)))
    INF = 1e18
    D = np.full((nG + 1, nC + 1), INF); D[0, 0] = 0; back = {}
    for i in range(nG + 1):
        for j in range(nC + 1):
            if D[i, j] >= INF: continue
            # groups i..i+k-1 are character j
            for k in (1, 2, 3, 4):
                if i + k > nG or j >= nC: break
                c = chars[j]
                cost = wcost(W[i + k - 1][1] - W[i][0], [c]) + vcost(G[i:i + k], c) + (0 if k == 1 else (0.5 * (k - 1) if c in MULTI else 4 * (k - 1)))
                if D[i, j] + cost < D[i + k, j + 1]: D[i + k, j + 1] = D[i, j] + cost; back[(i + k, j + 1)] = (i, j, k, 1)
            # group i is no character (a speck of dust, the scan's)
            if i < nG:
                cost = 3 + (2 if W[i][1] - W[i][0] > 0.25 * med * size else 0)
                if D[i, j] + cost < D[i + 1, j]: D[i + 1, j] = D[i, j] + cost; back[(i + 1, j)] = (i, j, 1, 0)
            # group i is characters j, j+1
            if i < nG and j + 2 <= nC:
                cost = wcost(W[i][1] - W[i][0], chars[j:j + 2]) + 3
                if D[i, j] + cost < D[i + 1, j + 2]: D[i + 1, j + 2] = D[i, j] + cost; back[(i + 1, j + 2)] = (i, j, 1, 2)
    if D[nG, nC] >= INF: return None, INF
    out, ij = [], (nG, nC)
    while ij != (0, 0):
        i, j, k, l = back[ij]
        if l == 0: pass
        elif l == 1: out.append((chars[j], [x for g in G[i:i + k] for x in g]))
        else: out += [(chars[j + 1], None), (chars[j], None)]
        ij = (i, j)
    return out[::-1], float(D[nG, nC])


def read_face(face, slant=None):
    size, fslant, blocks = FACES[face]
    slant = fslant if slant is None else slant
    occ, report = [], []
    read = [(bi, name, box, texts, at[0] if at else size, *lines_of(name, box, texts, slant))
            for bi, (name, box, texts, *at) in enumerate(blocks)]
    def emit(bi, name, box, I, lab, comps, baseline, li, seg, ch, g, start, bsize):
        x0, y0 = box[:2]
        cs = [comps[i] for i in g]
        gx0 = min(c['x'] for c in cs); gy0 = min(c['y'] for c in cs)
        gx1 = max(c['x'] + c['w'] for c in cs); gy1 = max(c['y'] + c['h'] for c in cs)
        pad = 4
        cx0, cy0 = max(gx0 - pad, 0), max(gy0 - pad, 0)
        cx1, cy1 = min(gx1 + pad, I.shape[1]), min(gy1 + pad, I.shape[0])
        mask = np.isin(lab[cy0:cy1, cx0:cx1], [c['i'] for c in cs]).astype(np.uint8)
        mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        crop = I[cy0:cy1, cx0:cx1] * mask
        occ.append(dict(char=ch, ink=crop, X0=cx0 + x0, Y0=cy0 + y0, x0=gx0 + x0, x1=gx1 + x0,
                        base=float(baseline((gx0 + gx1) / 2)) + y0, block=bi, line=li * 1000 + seg, start=start,
                        scan=name, size=bsize, slant=slant))
    def starts(text):
        s = []
        for w in text.split(' '): s += [True] + [False] * (len(w) - 1)
        return s
    # first the lines whose groups are as many as their characters
    pending, direct = [], []
    for bi, name, box, texts, bsize, lines, I, lab in read:
        for li, ((comps, G, baseline), text) in enumerate(zip(lines, texts)):
            chars = text.replace(' ', '')
            if len(G) != len(chars): pending.append((bi, name, box, texts, bsize, I, lab, li, comps, G, baseline, text)); continue
            direct.append((len(occ), (bi, name, box, texts, bsize, I, lab, li, comps, G, baseline, text)))
            for ch, g, st in zip(chars, G, starts(text)):
                emit(bi, name, box, I, lab, comps, baseline, li, 0, ch, g, st, bsize)
    # then the others, aligned by the characters' widths as the first found them
    E = {}
    for c in set(o['char'] for o in occ):
        E[c] = float(np.median([(o['x1'] - o['x0']) / o['size'] for o in occ if o['char'] == c]))
    json.dump(E, open(os.path.join(ROOT, 'build', f'ink-{face}.json'), 'w'), ensure_ascii=False)
    V = {}
    for c in set(o['char'] for o in occ):
        V[c] = float(np.median([(o['base'] - (o['Y0'] + o['ink'].shape[0] / 2)) / o['size'] for o in occ
                                if o['char'] == c]))
    # a character none of the face's matched lines has: its ink's width in the other faces read before (the
    # median of theirs, scaled by the ratio of this face's widths to theirs, over the characters both have)
    others = [json.load(open(p)) for p in glob.glob(os.path.join(ROOT, 'build', 'ink-*.json'))
              if not p.endswith(f'ink-{face}.json')]
    for c in set(MULTI_SIGNS) - set(E):
        v = [o[c] * np.median([E[k] / o[k] for k in E if k in o]) for o in others if c in o and set(E) & set(o)]
        if v: E[c] = float(np.median(v))
    # a line with as many groups as characters, but not one for one (a speck before it, two letters touching
    # further on): aligned like the others if that fits it much better
    drop = set()
    for at, line in direct:
        bi, name, box, texts, bsize, I, lab, li, comps, G, baseline, text = line
        chars = text.replace(' ', '')
        _, one = align(G, comps, chars, E, bsize, V, identity=True)
        res, best = align(G, comps, chars, E, bsize, V)
        if res is not None and best < min(0.8 * one, one - 4):
            drop.update(range(at, at + len(chars))); pending.append(line)
            report.append(f'block {bi} line {li}: as many groups as characters, but not one for one: {text}')
    occ = [o for k, o in enumerate(occ) if k not in drop]
    matched, aligned = len(occ), 0
    for bi, name, box, texts, bsize, I, lab, li, comps, G, baseline, text in pending:
        chars = text.replace(' ', '')
        res, cost = align(G, comps, chars, E, bsize, V)
        if res is None or cost > 2 * len(chars):
            report.append(f'block {bi} line {li}: {len(G)} groups, not {len(chars)}, and no good alignment: {text}')
            continue
        seg, prev_dropped = 0, False
        for (ch, g), st in zip(res, starts(text)):
            if g is None: seg += 1; continue
            emit(bi, name, box, I, lab, comps, baseline, li, seg, ch, g, st, bsize); aligned += 1
    return occ, report, (matched, aligned)


def best_slant(face):
    """an italic's slant: the one of a few that groups most of its lines' components as their characters"""
    size, slant, blocks = FACES[face]
    if not slant: return 0.0
    score = {}
    for s in (0.12, 0.16, 0.21, 0.26):
        n = 0
        for name, box, texts, *at in blocks:
            for (comps, G, _), text in zip(lines_of(name, box, texts, s)[0], texts):
                n += len(G) == len(text.replace(' ', ''))
        score[s] = n
    return max(score, key=lambda s: (score[s], -abs(s - 0.21)))


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    for face in [a for a in sys.argv[1:] if a in FACES] or list(FACES):
        slant = best_slant(face)
        occ, report, (matched, aligned) = read_face(face, slant)
        pickle.dump(occ, open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'wb'))
        chars = sorted(set(o['char'] for o in occ))
        print(f'{face}: {len(occ)} characters read ({matched} in lines that matched, {aligned} aligned), '
              f'{len(chars)} different' + (f', slant {slant}' if slant else ''))
        for r in report: print('  ', r)
