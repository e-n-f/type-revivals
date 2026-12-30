"""Read the AVS faces: Underwood's proportional ("variable spacing") typewriter faces, whose characters are
of several widths, each a whole number of the machine's units.

    python3 tools/avs.py            # build/occ-<Face>.pkl and build/units-<Face>.json, for all six
    python3 tools/avs.py contact    # also build/contact-<Face>.png

Reading: each line of a sample is cut into characters (its pieces of ink, those that overlap sideways taken
together: an i and its dot, the two marks of a "), which are matched to the line's text in order.  A line
whose count of characters doesn't match its text is reported and not used.

Widths: the carriage moves a whole number of units for each character.  Within a word, the centres of two
neighbours' ink are  (w_a + w_b) / 2 + d_b - d_a  apart, w a character's width and d the offset of its ink's
centre from the centre of its slug.  All the neighbour pairs of a face give a least-squares fit of w and d (with
priors: d near 0, w near the ink's width plus a margin); the unit is the size that makes the widths whole
numbers, the narrowest characters (i, l, the stops) taken as 2 units.  Each character's slug is then placed:
a word's slugs follow one another from a start fitted to its characters' ink, and a print's place in its slug
is what the build averages, as it does a fixed-pitch print's place in its cell.
"""
import sys, os, json, pickle, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sources as S
import read as R

BUILD = R.BUILD
FACTOR = 0.5                                        # the 1200-dpi scans, read at 600


def characters(L, ink, lab):
    """a line's characters, left to right: its pieces of ink grouped where they overlap sideways by more than a
    third of the narrower (an i and its dot; not two italic letters whose boxes just overlap)"""
    cs = sorted(L['comps'], key=lambda c: c['x'])
    par = list(range(len(cs)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    def ov(a, b): return min(a['x'] + a['w'], b['x'] + b['w']) - max(a['x'], b['x'])
    # A small piece, a dot, joins only the one large piece nearest it: Baudin's italic i's dot is over the j's
    # box more than its own stem's, and went with the j
    # (a dot: small and round, not a rule, as of Raphael's +-, long and thin)
    small = [c['a'] < 0.3 * np.median([d['a'] for d in cs]) and max(c['w'], c['h']) < 2.5 * min(c['w'], c['h'])
             for c in cs] if cs else []
    def pts(c):
        ys, xs = np.nonzero(lab[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']] == c['id'])
        return np.stack([ys + c['y'], xs + c['x']], 1).astype(float)
    def gap(a, b):           # (the least distance between their ink)
        pa, pb = pts(a), pts(b)
        return float(np.sqrt(((pa[:, None, :] - pb[None, :, :]) ** 2).sum(-1)).min())
    for i in range(len(cs)):
        if small[i]:
            # (the nearest of those it overlaps by a quarter of the narrower: an italic stem's top leans right,
            # under its dot, more than the stem's box shows)
            best = [(gap(cs[i], cs[j]), j) for j in range(len(cs))
                    if j != i and not small[j] and ov(cs[i], cs[j]) > 0.25 * min(cs[i]['w'], cs[j]['w'])]
            if best: par[f(i)] = f(min(best)[1]); continue
        for j in range(i + 1, len(cs)):
            if small[i] != small[j] and (small[j] and any(
                    not small[k] and ov(cs[j], cs[k]) > 0.25 * min(cs[j]['w'], cs[k]['w']) for k in range(len(cs)))):
                continue          # (j, small, goes with its own large piece)
            if ov(cs[i], cs[j]) > 0.34 * min(cs[i]['w'], cs[j]['w']): par[f(i)] = f(j)
    groups = {}
    for i, c in enumerate(cs): groups.setdefault(f(i), []).append(c)
    out = []
    for G in groups.values():
        x0 = min(c['x'] for c in G); x1 = max(c['x'] + c['w'] for c in G)
        y0 = min(c['y'] for c in G); y1 = max(c['y'] + c['h'] for c in G)
        m = np.zeros((y1 - y0, x1 - x0), bool)
        for c in G: m |= lab[y0:y1, x0:x1] == c['id']
        ys, xs = np.nonzero(m)
        w8 = ink[y0:y1, x0:x1][m]
        out.append(dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0, m=m, cx=x0 + float((xs * w8).sum() / w8.sum()),
                        a=int(m.sum())))
    return sorted(out, key=lambda g: g['x'])


# Rough widths in units (1/40 inch), for matching a line's ink to its text where characters touch or a sign is
# in pieces: Kent's, read where nothing touches
ROUGH = dict.fromkeys('iltfj\'"°', 2)
for _c in 'IJabcdeghknopqrsuvxyz0123456789#$&()*+,-./:=?_±': ROUGH[_c] = 4
for _c in 'LRX¢': ROUGH[_c] = 5
for _c in 'BCDEFHKNOPSTUVYZmw': ROUGH[_c] = 6
for _c in 'AGMQW': ROUGH[_c] = 7
ROUGH['@'] = 8; ROUGH['!'] = ROUGH[';'] = 3
# The signs' ink, in units: much narrower than their slugs, unlike a letter's (a full stop's ink is 1 unit of its 4).
# Matched by their slugs' widths, a line of signs is read out of step: @ and # taken together as the @, and
# every sign after it as its neighbour's
# (each the median of the faces whose sign lines read right first: Kent, Pintori, Raphael)
INK = {'±': 3.5, '@': 4.4, '#': 3.3, '$': 3.5, '%': 3.5, '¢': 3.0, '&': 4.3, '*': 2.9, '(': 1.4, ')': 1.4,
       '_': 4.3, '+': 3.5, '°': 1.9, '"': 2.3, ':': 1.1, '?': 2.7, '.': 1.1, ',': 1.1, '-': 2.9, '=': 3.7,
       '!': 1.1, "'": 0.9, ';': 1.1, '/': 3.5}
WIDTHS = (2, 4, 6, 8)                               # the machine's widths, in units
UNIT = 15.0                                         # px at 600 dpi


def expect(ch):
    """a character's expected ink width, px"""
    if ch in INK: return INK[ch] * UNIT
    return max(6.0, (ROUGH.get(ch, 4) - 0.9) * UNIT)


def merge(a, b):
    x0 = min(a['x'], b['x']); y0 = min(a['y'], b['y'])
    x1 = max(a['x'] + a['w'], b['x'] + b['w']); y1 = max(a['y'] + a['h'], b['y'] + b['h'])
    m = np.zeros((y1 - y0, x1 - x0), bool)
    for g in (a, b): m[g['y'] - y0:g['y'] - y0 + g['h'], g['x'] - x0:g['x'] - x0 + g['w']] |= g['m']
    return dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0, m=m, cx=(a['cx'] * a['a'] + b['cx'] * b['a']) / (a['a'] + b['a']),
                a=a['a'] + b['a'])


def split(g, e1, e2, ink):
    """a group of two touching characters, e1 and e2 px wide as expected, cut at its thinnest column near where
    those widths put the cut.  Where the thinnest columns run on, a bridge (the crossbar of Baudin's +-, run on to
    its @), the bridge goes with the character it continues"""
    cols = g['m'].sum(0).astype(float)
    c0 = int(round(e1 / (e1 + e2) * g['w'])); lo, hi = max(1, c0 - g['w'] // 6), min(g['w'] - 1, c0 + g['w'] // 6)
    cut = lo + int(np.argmin(cols[lo:hi])) if hi > lo else c0
    thin = cols[cut] + 1
    a = cut
    while a - 1 >= 1 and cols[a - 1] <= thin: a -= 1
    b = cut
    while b + 1 <= g['w'] - 1 and cols[b + 1] <= thin: b += 1
    # (the bridge goes with the side it continues: a stroke there in the same rows, as the +-'s crossbar; on the
    # other it meets a taller stroke, the @'s bowl)
    rows = g['m'][:, a:b + 1].any(1)
    def cont(c):
        if c < 0 or c >= g['w']: return 0.0
        col = g['m'][:, c]
        return (rows & col).sum() / max(1, col.sum())
    if a < b and (a > 1 or b < g['w'] - 2): cut = b + 1 if cont(a - 1) >= cont(b + 1) else a
    halves = []
    for a, b in ((0, cut), (cut, g['w'])):
        m = np.zeros_like(g['m']); m[:, a:b] = g['m'][:, a:b]; halves.append(m)
    # a piece apart from the rest, a dot, goes whole to the half whose other ink is nearer it, whichever side of
    # the cut it lies: Baudin's i, its stem run into the j's tail, has its dot right of the cut, over the j
    n, lab, st, _ = cv2.connectedComponentsWithStats(g['m'].astype(np.uint8), connectivity=8)
    if n > 2:
        big = int(np.argmax(st[1:, cv2.CC_STAT_AREA])) + 1
        w, h = st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT]
        small = [k for k in range(1, n) if k != big and st[k, cv2.CC_STAT_AREA] < 0.25 * st[big, cv2.CC_STAT_AREA]
                 and max(w[k], h[k]) < 2.5 * min(w[k], h[k])]       # (round: not Raphael's +-'s rule)
        rest = [h & ~np.isin(lab, small) for h in halves]
        if all(r.any() for r in rest):
            dist = [cv2.distanceTransform((~r).astype(np.uint8), cv2.DIST_L2, 3) for r in rest]
            for k in small:
                piece = lab == k
                near = int(np.argmin([d[piece].min() for d in dist]))
                for i, h in enumerate(halves): halves[i] = (h & ~piece) | (piece if i == near else False)
    out = []
    for m in halves:
        ys, xs = np.nonzero(m)
        if not len(xs): return None
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        sub = m[y0:y1, x0:x1]; w8 = ink[g['y'] + y0:g['y'] + y1, g['x'] + x0:g['x'] + x1][sub]
        out.append(dict(x=g['x'] + x0, y=g['y'] + y0, w=int(x1 - x0), h=int(y1 - y0), m=sub,
                        cx=g['x'] + x0 + float((np.nonzero(sub)[1] * w8).sum() / w8.sum()), a=int(sub.sum())))
    return out


def matched(chars, want, ink):
    """the line's groups made one per character of want: a group may be two touching characters (cut apart),
    or two or three groups one character (a sign in pieces), and a small group may be a speck of the page; the least costly such reading, by how far each width is from
    its character's expected one.  None if nothing fits"""
    n, m = len(chars), len(want)
    INF = 1e9; C = np.full((n + 1, m + 1), INF); B = {}; C[0, 0] = 0
    typical = float(np.median([g['a'] for g in chars])) if chars else 0.0
    # (a width's error weighs K times a cut or a join: else a line of signs of like widths is read a
    # character out of step, at small cost each, rather than with the one cut two touching signs need)
    # (and as a fraction of at least 2 units: a narrow sign's few pixels more, an italic parenthesis's, are
    # no great error)
    K = 4.0
    def c1(w, ch): e = expect(ch); return K * abs(w - e) / max(e, 2 * UNIT)
    def cost1(g, ch):     # (a speck isn't a letter or figure)
        return c1(g['w'], ch) + (2.0 if g['a'] < 0.12 * typical and ch.isalnum() else 0.0)
    for i in range(n + 1):
        for j in range(m + 1):
            c = C[i, j]
            if c >= INF: continue
            if i < n and j < m:                                     # one for one
                v = c + cost1(chars[i], want[j])
                if v < C[i + 1, j + 1]: C[i + 1, j + 1] = v; B[(i + 1, j + 1)] = (1, 1)
            if i < n:                                               # a speck of the page, passed over
                v = c + (0.3 if chars[i]['a'] < 0.12 * typical else 10.0)
                if v < C[i + 1, j]: C[i + 1, j] = v; B[(i + 1, j)] = (1, 0)
            if i < n and j + 1 < m:                                 # a group of two characters
                e = expect(want[j]) + expect(want[j + 1])
                v = c + 1.0 + K * abs(chars[i]['w'] - e) / max(e, 2 * UNIT)
                if v < C[i + 1, j + 2]: C[i + 1, j + 2] = v; B[(i + 1, j + 2)] = (1, 2)
            if i + 1 < n and j < m:                                 # a character in two groups
                g = chars[i + 1]['x'] + chars[i + 1]['w'] - chars[i]['x']
                v = c + 1.0 + c1(g, want[j])
                if v < C[i + 2, j + 1]: C[i + 2, j + 1] = v; B[(i + 2, j + 1)] = (2, 1)
            if i + 2 < n and j < m:                                 # in three (Avon's *: its arms apart)
                g = chars[i + 2]['x'] + chars[i + 2]['w'] - chars[i]['x']
                v = c + 1.5 + c1(g, want[j])
                if v < C[i + 3, j + 1]: C[i + 3, j + 1] = v; B[(i + 3, j + 1)] = (3, 1)
    if C[n, m] >= INF: return None
    out = []; i, j = n, m
    while (i, j) != (0, 0):
        di, dj = B[(i, j)]
        if dj == 0: pass
        elif (di, dj) == (1, 1): out.append(chars[i - 1])
        elif di == 2: out.append(merge(chars[i - 2], chars[i - 1]))
        elif di == 3: out.append(merge(merge(chars[i - 3], chars[i - 2]), chars[i - 1]))
        else:
            e1, e2 = expect(want[j - 2]), expect(want[j - 1])
            parts = split(chars[i - 1], e1, e2, ink)
            if parts is None: return None
            out += parts[::-1]
        i, j = i - di, j - dj
    return out[::-1]


def trim(crop):
    """a crop without the slivers at its sides: a piece of a neighbour (the end of Baudin's +-'s rule, cut off with
    its @), or a speck of the page beside a character (Baudin's j).  A piece under 6% of the ink at the crop's
    left or right end is dropped; a dot of an i, j, : or ?, far more, stays"""
    m = (crop > 0.02).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n <= 2: return crop
    area = st[1:, cv2.CC_STAT_AREA]; total = area.sum()
    xs = np.nonzero(m.any(axis=0))[0]; lo, hi = xs[0], xs[-1]
    for k in range(1, n):
        x0, w = st[k, cv2.CC_STAT_LEFT], st[k, cv2.CC_STAT_WIDTH]
        if area[k - 1] < 0.06 * total and (x0 <= lo + 3 or x0 + w - 1 >= hi - 3):
            crop = np.where(lab == k, 0, crop)
    return crop


def read_block(scan, box, texts):
    ink = R.ink_of(R.block_gray(scan, box, FACTOR))
    comps, lab = R.components(ink)
    lines, H = R.lines_of(comps)
    # one line found as two where its signs' feet differ (Windsor's ( ) _ beside its other signs): lines whose
    # baselines are less than a capital's height apart are one, on the lower's baseline
    merged = []
    for L in lines:
        if merged and L['base'] - merged[-1]['base'] < H:
            merged[-1] = dict(base=L['base'], top=min(L['top'], merged[-1]['top']),
                              comps=merged[-1]['comps'] + L['comps'])
        else: merged.append(L)
    lines = merged
    if len(lines) != len(texts):
        raise SystemExit(f'{scan} {box}: found {len(lines)} lines, expected {len(texts)}')
    occ = []; report = []
    for li, (L, text) in enumerate(zip(lines, texts)):
        chars = characters(L, ink, lab)
        want = [ch for ch in text if ch != ' ']
        chars = matched(chars, want, ink)
        if chars is None:
            report.append(f'line {li}: no match for "{text}"'); continue
        # the words: the text's, by its spaces
        wi, word = [], 0
        for i, ch in enumerate(text):
            if ch == ' ':
                if i and text[i - 1] != ' ': word += 1
            else: wi.append(word)
        # the baseline, sloped: through the feet of the characters that sit on it
        on = [(g, ch) for g, ch in zip(chars, want) if ch in R.BASE]
        feet = R.on_line([ch for _, ch in on], [(g['cx'], g['y'] + g['h']) for g, _ in on], H, f'{scan} line {li}')
        b, a = np.polyfit(*np.array(feet, float).T, 1) if len(feet) >= 4 else (0.0, L['base'])
        for idx, (g, ch) in enumerate(zip(chars, want)):
            m = g['m']
            grown = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
            Y0, X0 = max(0, g['y'] - 4), max(0, g['x'] - 4)
            Y1, X1 = min(ink.shape[0], g['y'] + g['h'] + 4), min(ink.shape[1], g['x'] + g['w'] + 4)
            full = np.zeros((Y1 - Y0, X1 - X0), bool)
            full[g['y'] - Y0:g['y'] - Y0 + g['h'], g['x'] - X0:g['x'] - X0 + g['w']] = grown[:g['h'], :g['w']] | m
            # (the grown mask's own margin: grown again on the padded canvas)
            full = cv2.dilate(full.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (ink[Y0:Y1, X0:X1] > 0.02)
            # (but not a neighbour's ink, within those few pixels of it: what another group has, or, of a group cut
            # in two, the other part)
            own = np.zeros_like(full)
            own[g['y'] - Y0:g['y'] - Y0 + g['h'], g['x'] - X0:g['x'] - X0 + g['w']] = m
            other = (lab[Y0:Y1, X0:X1] > 0) & ~own
            full &= ~cv2.dilate(other.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) | own
            crop = np.where(full, ink[Y0:Y1, X0:X1], 0).astype(np.float32)
            crop = trim(crop)
            occ.append(dict(ch=ch, ink=crop, X0=X0, Y0=Y0, factor=FACTOR, base=float(a + b * g['cx']),
                            cx=g['cx'], w=g['w'], x0=g['cx'], line=(scan, box, li), word=(scan, box, li, wi[idx]),
                            idx=idx, ref=li >= len(texts) - 4, first=idx == 0, scan=scan, top=g['y'],
                            bottom=g['y'] + g['h']))
    return occ, report


def read(face):
    occ = []
    for scan, box, _, texts in S.AVS[face]:
        o, report = read_block(scan, box, texts)
        occ += o
        for r in report: print(f'   {face}: {r}')
    return occ


def pairs_of(occ):
    """(a, b, distance between their ink centres) for neighbours in a word"""
    by = {}
    for o in occ: by.setdefault(o['word'], []).append(o)
    out = []
    for os_ in by.values():
        os_.sort(key=lambda o: o['idx'])
        for a, b in zip(os_, os_[1:]):
            # (not across a space typed between two signs: inks more than two units apart)
            if b['idx'] == a['idx'] + 1 and b['X0'] - (a['X0'] + a['ink'].shape[1]) < 2 * UNIT:
                out.append((a['ch'], b['ch'], b['cx'] - a['cx']))
    return out


def solve(pairs, ink, p=None, units=None):
    """the widths w and offsets d (px) of every character in the pairs, and the margin m (w - ink width); with
    units and p given, the widths fixed at units * p and only the offsets fitted"""
    chars = sorted(set(c for a, b, _ in pairs for c in (a, b)) | set(ink))
    ix = {c: i for i, c in enumerate(chars)}; n = len(chars)
    N = 2 * n + 1
    rows, ys, ws = [], [], []
    for a, b, D in pairs:
        r = np.zeros(N); r[ix[a]] += 0.5; r[ix[b]] += 0.5; r[n + ix[b]] += 1; r[n + ix[a]] -= 1
        rows.append(r); ys.append(D); ws.append(1.0)
    scale = float(np.median(list(ink.values())))
    for c in chars:
        r = np.zeros(N); r[n + ix[c]] = 1; rows.append(r); ys.append(0); ws.append(1 / (0.08 * scale))
        r = np.zeros(N); r[ix[c]] = 1
        if units is None: r[-1] = -1; ys.append(ink.get(c, scale)); ws.append(1 / (0.5 * scale))
        else: ys.append(units[c] * p); ws.append(100.0)
        rows.append(r)
    A, y, W = np.array(rows), np.array(ys), np.array(ws)
    wt = np.ones(len(pairs))
    for _ in range(4):
        Wt = W.copy(); Wt[:len(pairs)] *= wt
        x = np.linalg.lstsq(A * Wt[:, None], y * Wt, rcond=None)[0]
        res = (A @ x - y)[:len(pairs)]
        wt = np.where(np.abs(res) > 5 * (np.median(np.abs(res)) + 0.3), 0.0, 1.0)
    cnt = {c: 0 for c in chars}
    for (a, b, _), k in zip(pairs, wt):
        if k: cnt[a] += 1; cnt[b] += 1
    return ({c: float(x[ix[c]]) for c in chars}, {c: float(x[n + ix[c]]) for c in chars}, float(x[-1]), cnt,
            float(np.sqrt(np.mean(res[wt > 0] ** 2))))


def unit_of(w, cnt):
    """the unit in px: i, l and t 2 units; refined so that the well-seen widths are whole numbers"""
    p = float(np.median([w[c] for c in 'ilt' if c in w and cnt[c] >= 2])) / 2
    for _ in range(6):
        units = {c: max(2, round(w[c] / p)) for c in w}
        good = [c for c in units if cnt[c] >= 4]
        p = sum(w[c] * units[c] for c in good) / sum(units[c] ** 2 for c in good)
    return p, {c: max(2, round(w[c] / p)) for c in w}


def fit(faces):
    """one table of widths for all the AVS faces (their lower case comes out the same in each face's own fit,
    and a capital or sign seen once or twice in a face is seen ten times in all six): the unit in px from each
    face's own fit, then every face's pairs, in units, fitted together, with offsets of each face's own"""
    P, pairs, ink = {}, [], {}
    for face, occ in faces.items():
        pr = pairs_of(occ)
        iw = {}
        for o in occ: iw.setdefault(o['ch'], []).append(o['w'])
        iw = {c: float(np.median(v)) for c, v in iw.items()}
        w, d, m, cnt, rms = solve(pr, iw)
        P[face] = unit_of(w, cnt)[0]
        # in units, the characters named by face for their offsets
        pairs += [((face, a), (face, b), D / P[face]) for a, b, D in pr]
        for c, v in iw.items(): ink.setdefault(c, []).append(v / P[face])
    ink = {c: float(np.median(v)) for c, v in ink.items()}
    chars = sorted(ink); keys = sorted(set(k for a, b, _ in pairs for k in (a, b)))
    ix = {c: i for i, c in enumerate(chars)}; kx = {k: i for i, k in enumerate(keys)}
    n, K = len(chars), len(keys)
    def lsq(units=None):
        N = n + K + 1
        rows, ys, ws = [], [], []
        for a, b, D in pairs:
            r = np.zeros(N); r[ix[a[1]]] += 0.5; r[ix[b[1]]] += 0.5; r[n + kx[b]] += 1; r[n + kx[a]] -= 1
            rows.append(r); ys.append(D); ws.append(1.0)
        for k in keys:
            r = np.zeros(N); r[n + kx[k]] = 1; rows.append(r); ys.append(0.0); ws.append(1 / 0.3)
        for c in chars:
            r = np.zeros(N); r[ix[c]] = 1
            if units is None: r[-1] = -1; ys.append(ink[c]); ws.append(1 / 2.0)
            else: ys.append(units[c]); ws.append(100.0)
            rows.append(r)
        A, y, W = np.array(rows), np.array(ys), np.array(ws)
        wt = np.ones(len(pairs))
        for _ in range(4):
            Wt = W.copy(); Wt[:len(pairs)] *= wt
            x = np.linalg.lstsq(A * Wt[:, None], y * Wt, rcond=None)[0]
            res = (A @ x - y)[:len(pairs)]
            wt = np.where(np.abs(res) > 5 * (np.median(np.abs(res)) + 0.03), 0.0, 1.0)
        cnt = {c: 0 for c in chars}
        for (a, b, _), k in zip(pairs, wt):
            if k: cnt[a[1]] += 1; cnt[b[1]] += 1
        return x, res, wt, cnt
    x, res, wt, cnt = lsq()
    w = {c: float(x[ix[c]]) for c in chars}; m = float(x[-1])
    units = {c: min(WIDTHS, key=lambda u: abs(u - w[c])) for c in chars}
    rule = {c: 'fit' for c in chars}
    for c in chars:
        if cnt[c] < 2: units[c] = min(WIDTHS, key=lambda u: abs(u - ink[c] - m)); rule[c] = 'ink'
    figs = [c for c in '0123456789' if c in units]
    u = int(round(float(np.median([w[c] for c in figs]))))
    for c in figs: units[c] = u; rule[c] = 'figures'           # all one width, as on every typewriter
    x2, res2, wt2, _ = lsq(units)
    rms = float(np.sqrt(np.mean(res2[wt2 > 0] ** 2)))
    print(f'AVS: {len(pairs)} pairs, {int((wt2 == 0).sum())} not used; rms {rms:.3f} unit in whole units;'
          f' margin {m:.2f} unit')
    print('   ', ' '.join(f'{c}{units[c]}' + ('' if rule[c] == 'fit' else '*') for c in chars))
    print('   (fitted:', ' '.join(f'{c}{w[c]:.2f}' for c in chars if rule[c] == 'fit' and abs(w[c] - units[c]) > 0.25), ')')
    out = {}
    for face, occ in faces.items():
        # a letter of another width in this face than in the table: Kent's and Windsor's I, a bare stroke, is 2
        # units where the serifed faces' is 4.  Each letter seen in two pairs or more is tried 2 units narrower
        # and wider, with the face's other widths the table's; a width is kept that halves the error of the
        # letter's pairs
        own = dict(units)
        pr = [(a, b, D / P[face]) for a, b, D in pairs_of(occ)]
        def err(c, u):
            t = dict(own); t[c] = u
            r = [D - (t[a] + t[b]) / 2 for a, b, D in pr if c in (a, b)]
            # (the offsets of a character's ink in its slug are small: a pair's error is how far its
            # distance is from the widths' mean, less the line's typical)
            return float(np.mean(np.abs(np.array(r) - np.median([D - (own[a] + own[b]) / 2 for a, b, D in pr]))))
        for c in sorted(units):
            if not c.isalpha() or sum(c in (a, b) for a, b, _ in pr) < 2: continue
            e0 = err(c, units[c])
            best = min((u for u in WIDTHS if abs(u - units[c]) == 2), key=lambda u: err(c, u))
            if err(c, best) < 0.5 * e0 and e0 > 0.5: own[c] = best
        changed = {c: own[c] for c in own if own[c] != units[c]}
        if changed: print(f'   {face}: its own widths {changed}')
        # the offsets of the face's characters in their slugs, refitted with its own widths
        iw = {}
        for o in occ: iw.setdefault(o['ch'], []).append(o['w'])
        iw = {c: float(np.median(v)) for c, v in iw.items()}
        _, off, _, _, frms = solve(pairs_of(occ), iw, P[face], own)
        print(f'   {face}: unit {P[face]:.2f} px, rms {frms:.2f} px')
        out[face] = dict(pitch=P[face], units=own, offset=off, rule=rule, count=cnt, rms=rms, margin=m)
    return out


def place_slugs(occ, U):
    """each print's slug centre (x0, scan px at the read scale): a word's slugs follow one another by their units,
    from the start that best fits its characters' ink centres"""
    p, units, d = U['pitch'], U['units'], U['offset']
    by = {}
    for o in occ: by.setdefault(o['word'], []).append(o)
    runs = []
    for os_ in by.values():
        os_.sort(key=lambda o: o['idx'])
        # (a word broken where its neighbours are more than 1.5 units further apart than their widths allow:
        # a half-space typed there, as after Avon's " and Windsor's ', the rest of the line 2 units on)
        run = [os_[0]]
        for a, b in zip(os_, os_[1:]):
            far = (b['cx'] - d.get(b['ch'], 0.0)) - (a['cx'] - d.get(a['ch'], 0.0)) - p * (units[a['ch']] + units[b['ch']]) / 2
            if far > 1.5 * p: runs.append(run); run = []
            run.append(b)
        runs.append(run)
    for os_ in runs:
        pos, P = 0.0, []
        for o in os_:
            P.append(pos + units[o['ch']] / 2); pos += units[o['ch']]
        s = float(np.median([o['cx'] - d.get(o['ch'], 0.0) - p * q for o, q in zip(os_, P)]))
        for o, q in zip(os_, P): o['x0'] = s + p * q


def contact(face, occ, out):
    R.contact(face, occ, out)


if __name__ == '__main__':
    os.makedirs(BUILD, exist_ok=True)
    faces = {face: read(face) for face in S.AVS}            # (all six: their widths are fitted together)
    table = fit(faces)
    for face, occ in faces.items():
        U = table[face]
        place_slugs(occ, U)
        json.dump(U, open(os.path.join(BUILD, f'units-{face}.json'), 'w'), indent=1, ensure_ascii=False)
        pickle.dump(dict(occ=occ, pitches=[(U['pitch'], 'AVS')], leads=[]),
                    open(os.path.join(BUILD, f'occ-{face}.pkl'), 'wb'))
        if 'contact' in sys.argv: contact(face, occ, os.path.join(BUILD, f'contact-{face}.png'))
