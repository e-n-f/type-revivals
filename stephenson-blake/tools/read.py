"""Read a face's page: its lines of type, each cut into its characters, matched to the line's text.

Each line of type is a band of rows with ink, taller than a size's label; its pieces of ink are grouped where they
overlap sideways (a dot with its stem, the two parts of a colon), specks of the page are passed over, and sorts
that print touching (the crossbars of the ﬀ ﬂ ﬃ ﬄ ligatures run into each other) are cut at their thinnest column.
A line's baseline is a straight line through the feet of its flat-footed characters.  Each print is kept with its
size: the em of a size is its body, the point being 0.013837 inch (Stephenson Blake's, the American point).

    python3 tools/read.py [face ...]      # build/read-<Face>.pkl, and build/read-<Face>.png to check the reading
"""
import os, sys, pickle, numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sources as S

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.join(HERE, '..')
SCANS, BUILD = os.path.join(ROOT, 'scans'), os.path.join(ROOT, 'build')
DPI = 1200
POINT = 0.013837                     # inch
LEFT = 300                           # px: the binding's holes are left of this
EDGE = 450                           # px at a page's right edge passed over: the binding's holes and tabs
TALL = 150                           # px: a band of ink taller than this is a line of type, not a label
# characters whose feet are flat on the baseline
FLAT = set('ABDEFHIKLMNPRTXZÆŒhiklmnrxz12457')
FLAT |= {S.LINING[d] for d in '12457'}          # (Caslon Old Face's uniform figures)


def em_px(size):
    return size * POINT * DPI


def gray(scan):
    return np.asarray(Image.open(os.path.join(SCANS, scan)).convert('L'), np.float32) / 255


# An italic page is read upright: sheared by its slant about the page's middle row, so that letters that overhang one
# another (a kerned f, an i against a j) stand apart.  Each line's baseline keeps its sorts' origins in place, and
# the build turns the traced outlines back to the slant.
PAD = 1600                           # px added at each side of a sheared page


def page(face):
    """the face's page, grey; an italic one upright, and the shear's (tan, middle row)"""
    F = S.FACES[face]
    g = gray(F['scan'])
    g[:, g.shape[1] - EDGE:] = 1.0             # (a left-hand page's binding is at its right)
    if not F.get('slant'): return g, None
    g = g.copy(); g[:, :LEFT] = 1.0
    t = np.tan(np.radians(F['slant'])); y0 = g.shape[0] / 2
    M = np.float32([[1, t, PAD - t * y0], [0, 1, 0]])
    g = cv2.warpAffine(g, M, (g.shape[1] + 2 * PAD, g.shape[0]), flags=cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_CONSTANT, borderValue=1.0)
    return g, (t, y0)


def unsheared_x(x, y, shear):
    """a point's x on the page as scanned, from its x on the upright page"""
    if not shear: return x
    t, y0 = shear
    return x - t * (y - y0) - PAD


def bands(ink, tall=TALL):
    """the page's lines of type: (top, bottom) rows"""
    on = ink[:, LEFT:].sum(1) > 3
    out, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i > tall: out.append((i, j))
            i = j
        else: i += 1
    return out


def groups_of(lab, st, keep):
    """components grouped where they overlap sideways by more than 0.3 of the narrower"""
    xs = sorted(keep, key=lambda i: st[i, 0])
    out = []
    for i in xs:
        x0, x1 = st[i, 0], st[i, 0] + st[i, 2]
        for G in out:
            g0, g1 = G['x0'], G['x1']
            if min(x1, g1) - max(x0, g0) > 0.3 * min(x1 - x0, g1 - g0):
                G['ids'].append(i); G['x0'], G['x1'] = min(g0, x0), max(g1, x1); break
        else: out.append(dict(ids=[i], x0=x0, x1=x1))
    return sorted(out, key=lambda G: G['x0'])


def split(G, mask, n):
    """a group of n touching sorts cut into n at its thinnest columns, near where equal shares would put the cuts"""
    m = mask[:, G['x0']:G['x1']]
    prof = m.sum(0).astype(float)
    W = G['x1'] - G['x0']; cuts = []
    for k in range(1, n):
        c = int(W * k / n); r = int(W / n * 0.35)
        lo, hi = max(1, c - r), min(W - 1, c + r)
        cuts.append(lo + int(np.argmin(prof[lo:hi])))
    edges = [0] + cuts + [W]
    return [dict(ids=G['ids'], x0=G['x0'] + a, x1=G['x0'] + b, cut=True) for a, b in zip(edges, edges[1:])]


def descenders(gs, lab, st, E):
    """In a kerned italic a descender's end (the ball of an f) can print apart from its stroke and lie under the
    sort before: a small piece wholly below the baseline goes to the neighbouring group whose own ink below the
    baseline (by more than an overshoot, 0.03 em) is nearest (Thorowgood Italic's ﬄ, whose f's ball lies 8 px from
    both it and the ﬃ; the ﬃ's nearby ink, an i's tail, dips only 5 px below the line)."""
    area = lambda i: st[i, 4]
    big = [i for G in gs for i in G['ids'] if area(i) >= 0.3 * np.median([area(j) for H in gs for j in H['ids']])]
    base = float(np.median([st[i, 1] + st[i, 3] for i in big]))
    gs = [dict(G, ids=list(G['ids'])) for G in gs]
    for k, G in enumerate(gs):
        tot = sum(area(i) for i in G['ids'])
        for i in list(G['ids']):
            if len(G['ids']) < 2 or area(i) >= 0.15 * tot or st[i, 1] <= base: continue
            best = None
            for j in (k - 1, k, k + 1):
                if not 0 <= j < len(gs): continue
                own = np.isin(lab, [q for q in gs[j]['ids'] if q != i]); own[:int(np.ceil(base + 0.03 * E))] = False
                if not own.any(): continue
                d = cv2.distanceTransform((~own).astype(np.uint8), cv2.DIST_L2, 5)[lab == i].min()
                if best is None or d < best[0]: best = (d, j)
            if best and best[1] != k:
                G['ids'].remove(i); gs[best[1]]['ids'].append(i)
    for G in gs:
        G['x0'] = int(min(st[i, 0] for i in G['ids'])); G['x1'] = int(max(st[i, 0] + st[i, 2] for i in G['ids']))
    return gs


def split_seam(G, lab, n):
    """a group of n touching sorts cut into n along seams: each a path from top to bottom through the least ink,
    moving at most a pixel sideways a row, near where equal shares would put it.  For an italic, whose kerned sorts
    overhang one another so that no column parts them (Thorowgood's ﬃ and the ball of the ﬄ's f beneath it).  A
    piece of ink the seam leaves nine tenths on one side goes wholly to that side."""
    if n == 1: return [G]
    inside = np.isin(lab, G['ids']) & G.get('region', True)
    m = inside[:, G['x0']:G['x1']]
    H, W = m.shape
    c = int(W / n); r = max(2, int(W / n * 0.35))
    cost = m.astype(float) + 1e-3
    cost[:, :max(1, c - r)] = np.inf; cost[:, min(W - 1, c + r):] = np.inf
    M = cost.copy(); back = np.zeros((H, W), int)
    for y in range(1, H):
        prev = np.stack([np.r_[np.inf, M[y - 1, :-1]], M[y - 1], np.r_[M[y - 1, 1:], np.inf]])
        k = np.argmin(prev, 0); back[y] = k - 1
        M[y] += prev[k, np.arange(W)]
    seam = np.zeros(H, int); seam[-1] = int(np.argmin(M[-1]))
    for y in range(H - 1, 0, -1): seam[y - 1] = seam[y] + back[y, seam[y]]
    left = np.zeros_like(inside)
    cols = np.arange(lab.shape[1])[None, :]
    left[:] = cols < (G['x0'] + seam)[:, None]
    for i in G['ids']:
        piece = (lab == i) & inside
        f = (piece & left).sum() / max(1, piece.sum())
        if f > 0.9: left |= piece
        elif f < 0.1: left &= ~piece
    out = []
    for side in (inside & left, inside & ~left):
        xs = np.nonzero(side.any(0))[0]
        out.append(dict(ids=G['ids'], x0=int(xs.min()), x1=int(xs.max()) + 1, cut=True, region=side))
    return out[:1] + split_seam(out[1], lab, n - 1)


def read_line(ink, a, b, size, text, kerned=False, oldstyle=False, pieces=False, notflat=''):
    sub = ink[a:b]
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub.astype(np.uint8), 8)
    E = em_px(size)
    speck = (0.02 * E) ** 2                                    # (a full stop is about 0.1 em across)
    keep = [i for i in range(1, n) if st[i, 4] >= speck and st[i, 0] >= LEFT]
    gs = groups_of(lab, st, keep)
    chars = [c for c in text if c != ' ']
    if kerned: gs = descenders(gs, lab, st, E)
    # with groups to spare, one too small to be a sort, or a mark on its own, and far from any other, is dust (the
    # smallest mark, a full stop, is some 0.01 em²)
    if len(gs) > len(chars):
        gs = [G for k, G in enumerate(gs) if sum(st[i, 4] for i in G['ids']) >= 0.002 * E * E or
              min([G['x0'] - H['x1'] for H in gs[:k]] + [H['x0'] - G['x1'] for H in gs[k + 1:]]) < 0.1 * E]
    # and a small mark beyond either end of the line, more than 1.5 em from it (Modern No. 17 Italic's figures)
    while len(gs) > len(chars) and len(gs) > 1:
        area = lambda G: sum(st[i, 4] for i in G['ids'])
        if area(gs[0]) < 0.01 * E * E and gs[1]['x0'] - gs[0]['x1'] > 1.5 * E: gs = gs[1:]
        elif area(gs[-1]) < 0.01 * E * E and gs[-1]['x0'] - gs[-2]['x1'] > 1.5 * E: gs = gs[:-1]
        else: break
    # a sort printed as two pieces side by side, joined: the parallel sign ‖'s two bars, narrow and close; a double
    # quote's two marks, close and high above the baseline
    bottom = lambda G: max(st[i, 1] + st[i, 3] for i in G['ids'])
    foot = np.median([bottom(G) for G in gs]) if gs else 0
    for c, wide, high in (('‖', 0.06, False), ('“', 0.25, True), ('”', 0.25, True)):
        for _ in range(chars.count(c)):
            two = [k for k in range(len(gs) - 1) if max(gs[k]['x1'] - gs[k]['x0'], gs[k + 1]['x1'] - gs[k + 1]['x0'])
                   < wide * E and gs[k + 1]['x0'] - gs[k]['x1'] < 0.2 * E
                   and (not high or max(bottom(gs[k]), bottom(gs[k + 1])) < foot - 0.2 * E)]
            if len(gs) > len(chars) and two:
                k = two[0]; A, B = gs[k], gs[k + 1]
                gs[k:k + 2] = [dict(ids=A['ids'] + B['ids'], x0=A['x0'], x1=B['x1'])]
    # a sort printed in pieces (Baskerville Old Face 24 pt y's right arm, Thorowgood 18 pt k's arm): a small group joined to the neighbour it nearly
    # touches, the nearest first
    area = lambda G: sum(st[i, 4] for i in G['ids'])
    while len(gs) > len(chars):
        med = np.median([area(G) for G in gs])
        pairs = [(gs[k + 1]['x0'] - gs[k]['x1'], k) for k in range(len(gs) - 1)
                 if min(area(gs[k]), area(gs[k + 1])) < 0.6 * med]
        if not pairs: break
        gap, k = min(pairs)
        if gap > 0.03 * E: break
        # (of pieces within reach, the least first, if one is far smaller than any sort: Modern No. 20 Italic's
        # 14 pt e, light and overlapping its f, is not its æ's scrap)
        tiny = [(min(area(gs[k]), area(gs[k + 1])), k) for g_, k in pairs if g_ <= 0.03 * E
                and min(area(gs[k]), area(gs[k + 1])) < 0.05 * med]
        if tiny: k = min(tiny)[1]
        A, B = gs[k], gs[k + 1]
        gs[k:k + 2] = [dict(ids=A['ids'] + B['ids'], x0=min(A['x0'], B['x0']), x1=max(A['x1'], B['x1']))]
    # (a face whose sorts print in pieces, Granby Shadow's letters and their shadows apart: the closest groups joined
    # until the counts agree)
    # a sort broken in two at a hairline, both halves large (Modern No. 20 Italic's 14 pt M): if there are still too
    # many groups, the two that overlap most (by more than 0.05 em), joined
    while len(gs) > len(chars):
        gap, k = min((gs[k + 1]['x0'] - gs[k]['x1'], k) for k in range(len(gs) - 1))
        if gap > -0.05 * E and not pieces: break
        A, B = gs[k], gs[k + 1]
        gs[k:k + 2] = [dict(ids=A['ids'] + B['ids'], x0=min(A['x0'], B['x0']), x1=max(A['x1'], B['x1']))]
    # sorts that overlap without touching (Caslon's j, its tail under the i before it): a group of two or more large
    # pieces side by side, split between them, its small pieces going to the nearer, before any cut
    while len(gs) < len(chars):
        big = lambda G: [i for i in G['ids'] if st[i, 4] > 0.003 * E * E]
        cands = []
        for k, G in enumerate(gs):
            b_ = sorted(big(G), key=lambda i: st[i, 0] + st[i, 2] / 2)
            if len(b_) < 2: continue
            cx = [st[i, 0] + st[i, 2] / 2 for i in b_]
            j = int(np.argmax(np.diff(cx)))
            if cx[j + 1] - cx[j] > 0.15 * E: cands.append((len(G['ids']), cx[j + 1] - cx[j], k, b_[:j + 1], b_[j + 1:]))
        if not cands: break
        *_, k, L_, R_ = max(cands)      # (the group of most pieces first: i j's stems and dots, before Q͜u)
        mid = (max(st[i, 0] + st[i, 2] / 2 for i in L_) + min(st[i, 0] + st[i, 2] / 2 for i in R_)) / 2
        L_, R_ = list(L_), list(R_)
        for i in gs[k]['ids']:
            if i not in L_ and i not in R_: (L_ if st[i, 0] + st[i, 2] / 2 < mid else R_).append(i)
        part = lambda ids: dict(ids=ids, x0=min(st[i, 0] for i in ids), x1=max(st[i, 0] + st[i, 2] for i in ids))
        gs[k:k + 1] = [part(L_), part(R_)]
    # touching sorts: the widest groups, relative to their height, cut until the counts agree
    while len(gs) < len(chars):
        hs = [max(1, np.ptp([st[i, 1] for i in G['ids']] + [st[i, 1] + st[i, 3] for i in G['ids']])) for G in gs]
        w = [(G['x1'] - G['x0']) / h for G, h in zip(gs, hs)]
        # (a mark shorter than 0.3 em, a hyphen or a dash, is no pair of sorts, wide as it is for its height: Granby
        # Condensed's 10 point hyphen, beside its touching 3 and 4)
        if any(h >= 0.3 * E for h in hs): w = [x if h >= 0.3 * E else 0 for x, h in zip(w, hs)]
        k = int(np.argmax(w)); gs[k:k + 1] = split_seam(gs[k], lab, 2) if kerned else split(gs[k], sub[:, :] > 0, 2)
    if len(gs) != len(chars):
        raise SystemExit(f'line at {a}-{b} ({size} pt): {len(gs)} groups for {len(chars)} characters "{text}"')
    # the words: which neighbours are set together
    word, wi = 0, []
    for i, c in enumerate(text):
        if c == ' ': word += 1
        else: wi.append(word)
    out = []
    for G, ch, w in zip(gs, chars, wi):
        m = np.isin(lab, G['ids'])
        if 'region' in G: m &= G['region']
        else: m[:, :G['x0']] = False; m[:, G['x1']:] = False
        ys, xs = np.nonzero(m)
        out.append(dict(ch=ch, size=size, word=w, x0=int(xs.min()), x1=int(xs.max()) + 1, y0=int(ys.min()) + a,
                        y1=int(ys.max()) + 1 + a, mask=m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))
    # (old-style figures, some hanging below the line, aren't flat feet; one or two feet alone, a level line by them)
    feet = [((o['x0'] + o['x1']) / 2, o['y1']) for o in out
            if o['ch'] in FLAT and o['ch'] not in notflat and not (oldstyle and o['ch'] in '3457')]
    if len(feet) >= 3:
        fx, fy = np.array(feet, float).T; keep = np.ones(len(fx), bool)
        for _ in range(3):
            slope, icpt = np.polyfit(fx[keep], fy[keep], 1)
            r = fy - (icpt + slope * fx); keep = np.abs(r) < max(2.0, 2.5 * np.median(np.abs(r[keep])))
    elif feet and oldstyle: return out, ('feet', feet)     # (fitted in read(), at the page's slope)
    else: slope, icpt = 0.0, float(np.median([o['y1'] for o in out]))
    for o in out: o['base'] = float(icpt + slope * (o['x0'] + o['x1']) / 2)
    return out, (slope, icpt)


def read(face):
    F = S.FACES[face]
    g, shear = page(face); ink = g < F.get('ink', 0.5)
    # specks of the page too close to a sort to tell from one, cleared by hand (x0, y0, x1, y1): Vibia Titling's,
    # between its 18 point 3 and 4
    for x0, y0, x1, y1 in F.get('erase', ()):    # (in the scan's pixels: on an italic page, moved with the shear)
        d = int(round(shear[0] * ((y0 + y1) / 2 - shear[1]))) + PAD if shear else 0
        ink[y0:y1, x0 + d:x1 + d] = False
    bs = bands(ink)
    # two lines of type touching (Old Style No. 5 Italic's Q and J reaching down into the ascenders below): the band
    # cut at its emptiest row between 30 and 70 per cent of its height
    for k in sorted(F.get('touching', ()), reverse=True):
        a_, b_ = bs[k]; rows = ink[a_:b_, LEFT:].sum(1); lo, hi = int(0.3 * (b_ - a_)), int(0.7 * (b_ - a_))
        cut = a_ + lo + int(np.argmin(rows[lo:hi]))
        bs[k:k + 1] = [(a_, cut), (cut, b_)]
        # (or, for a face that asks, each line kept whole and given the band's ink by blob, a blob going to the line
        # holding most of it: Verona Bold Condensed's ( and [ reaching down beside the lower case below, left whole)
        if F.get('part'):
            n, lab, _, _ = cv2.connectedComponentsWithStats(ink[a_:b_].astype(np.uint8), connectivity=8)
            above = np.bincount(lab[:cut - a_].ravel(), minlength=n) > np.bincount(lab[cut - a_:].ravel(), minlength=n)
            above[0] = False
            up = above[lab]; lo_ = ~up & ink[a_:b_]
            # (each line's band the rows its own blobs span, as if it stood apart)
            ru, rl = np.nonzero(up.any(1))[0], np.nonzero(lo_.any(1))[0]
            bs[k:k + 2] = [(a_, a_ + ru[-1] + 1, ('part', up, a_)), (a_ + rl[0], b_, ('part', lo_, a_))]
            continue
        # (the foot of a tail cut off at the parting, short and starting at its row, left with the line above, for a
        # face that asks: Old Style No. 2 Italic's Q over the $ below)
        if not F.get('drop_cut'): continue
        n, lab, st, _ = cv2.connectedComponentsWithStats(ink[cut:b_].astype(np.uint8), connectivity=8)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_TOP] == 0 and st[i, cv2.CC_STAT_HEIGHT] < 0.25 * (b_ - cut):
                ink[cut:b_][lab == i] = False
    if F.get('more'): bs = bs[:len(F['lines'])]     # the page's smaller sizes, below the lines read, left out
    if len(bs) != len(F['lines']):
        raise SystemExit(f'{face}: {len(bs)} lines of type found, {len(F["lines"])} expected: {bs}')
    occ, lines = [], []
    for li, (band, (size, text)) in enumerate(zip(bs, F['lines'])):
        (a, b), mine = band[:2], ink
        if len(band) > 2:                # (a parted line: the band's ink its own blobs only)
            _, m, o = band[2]; mine = ink.copy(); mine[o:o + len(m)] = m
        if text is None:                 # a line not read (it counts among the bands, and is passed over)
            lines.append(dict(top=a, bottom=b, size=size, text=None, fit=None)); continue
        os_, fit = read_line(mine, a, b, size, text, kerned=F.get('kerned', False), oldstyle=F.get('oldstyle', False), pieces=F.get('pieces', False), notflat=F.get('notflat', ''))
        for o in os_:
            o['line'] = li
            o['gray'] = g[o['y0']:o['y1'], o['x0']:o['x1']].copy()
        occ += os_; lines.append(dict(top=a, bottom=b, size=size, text=text, fit=fit))
    # the page's columns, below its full-width lines (Granby Light's 14 to 8 point, two to a row): each read as a page
    # of its own, its ink outside its columns and above its top row cleared, its lines numbered on from the page's.
    # A column's small sizes are shorter than TALL: its lines of type are those taller than half its least size's em
    # (its size labels are shorter); the lines below those listed are left out
    for C in F.get('columns', ()):
        (x0, x1), y0 = C['x'], C['top']
        ci = np.zeros_like(ink)
        if shear:                  # (an italic page is sheared upright: its columns' sides lean with it)
            for y in range(y0, ink.shape[0]):
                d = int(round(shear[0] * (y - shear[1]))) + PAD; ci[y, x0 + d:x1 + d] = ink[y, x0 + d:x1 + d]
        else: ci[y0:, x0:x1] = ink[y0:, x0:x1]
        cb = bands(ci, tall=0.5 * em_px(min(sz for sz, _ in C['lines'])))[:len(C['lines'])]
        if len(cb) != len(C['lines']):
            raise SystemExit(f'{face}: column {C["x"]}: {len(cb)} lines of type found, {len(C["lines"])} expected: {cb}')
        for (a, b), (size, text) in zip(cb, C['lines']):
            li = len(lines)
            if text is None:
                lines.append(dict(top=a, bottom=b, size=size, text=None, fit=None)); continue
            os_, fit = read_line(ci, a, b, size, text, kerned=F.get('kerned', False), oldstyle=F.get('oldstyle', False), pieces=F.get('pieces', False), notflat=F.get('notflat', ''))
            for o in os_:
                o['line'] = li
                o['gray'] = g[o['y0']:o['y1'], o['x0']:o['x1']].copy()
            occ += os_; lines.append(dict(top=a, bottom=b, size=size, text=text, fit=fit))
    # a line of one or two flat feet: its baseline at the median slope of the page's other lines, through them
    slopes = [L['fit'][0] for L in lines if L['fit'] and L['fit'][0] != 'feet']
    for li, L in enumerate(lines):
        if L['fit'] and L['fit'][0] == 'feet':
            slope = float(np.median(slopes)) if slopes else 0.0
            icpt = float(np.median([y - slope * x for x, y in L['fit'][1]]))
            L['fit'] = (slope, icpt)
            for o in occ:
                if o['line'] == li: o['base'] = icpt + slope * (o['x0'] + o['x1']) / 2
    # a face whose capitals all curl below the line (Festival Text's), for a face that asks: a line of them alone,
    # with too few other flat feet to fit, set by the capitals' tops, at the cap height they stand at on the lines
    # that have a baseline of their own (its figures', or its lower case's)
    if F.get('captops'):
        flat = lambda L: [c for c in L['text'] or '' if c in FLAT and c not in F.get('notflat', '')]
        caps = lambda o: o['ch'].isupper()
        fitted = [li for li, L in enumerate(lines) if len(flat(L)) >= 3]
        r = float(np.median([(o['base'] - o['y0']) / em_px(o['size']) for o in occ if o['line'] in fitted and caps(o)]))
        slope = float(np.median(slopes)) if slopes else 0.0
        for li, L in enumerate(lines):
            if li in fitted or not L['text']: continue
            mine = [o for o in occ if o['line'] == li]
            icpt = float(np.median([o['y0'] - slope * (o['x0'] + o['x1']) / 2 for o in mine if caps(o)])) + r * em_px(L['size'])
            L['fit'] = (slope, icpt)
            for o in mine: o['base'] = icpt + slope * (o['x0'] + o['x1']) / 2
    # a face whose capitals stand at their own depths, some curling below the line and some standing above it
    # (Saxon Black's): its capitals left out of every line's fit (in its notflat), each capital's depth below the line
    # learned from the lines with a baseline of their own (its figures', or its lower case's), and each line of
    # capitals alone set by the depths of those it shows, line by line as more capitals' depths are known
    if F.get('capfit'):
        flat = lambda L: [c for c in L['text'] or '' if c in FLAT and c not in F.get('notflat', '')]
        # (or, given as a list, the lines whose own fit already stands, its capitals among their feet)
        cf = F['capfit']
        done = set(cf) if isinstance(cf, list) else {li for li, L in enumerate(lines) if len(flat(L)) >= 3}
        todo = [li for li, L in enumerate(lines) if li not in done and any(c.isupper() for c in L['text'] or '')]
        slope = float(np.median(slopes)) if slopes else 0.0
        while todo:
            depth = {}
            for o in occ:
                if o['line'] in done and (o['ch'].isupper() or o['ch'].isdigit()):   # (and figures, where shown)
                    depth.setdefault(o['ch'], []).append((o['y1'] - o['base']) / em_px(o['size']))
            depth = {c: float(np.median(v)) for c, v in depth.items()}
            known = lambda li: [o for o in occ if o['line'] == li and o['ch'] in depth]
            li = max(todo, key=lambda li: len(known(li)))
            if len(known(li)) < 2: raise SystemExit(f'{face}: line {li}: too few capitals of known depth to set it by')
            icpt = float(np.median([o['y1'] - depth[o['ch']] * em_px(o['size']) - slope * (o['x0'] + o['x1']) / 2
                                    for o in known(li)]))
            lines[li]['fit'] = (slope, icpt)
            for o in occ:
                if o['line'] == li: o['base'] = icpt + slope * (o['x0'] + o['x1']) / 2
            done.add(li); todo.remove(li)
    return dict(occ=occ, lines=lines, scan=F['scan'], shear=shear)


def contact(face, data, path):
    """the page (upright, for an italic), each character's box and its reading"""
    g = page(face)[0]
    im = Image.fromarray((g * 255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
    for o in data['occ']:
        d.rectangle((o['x0'], o['y0'], o['x1'], o['y1']), outline=(255, 0, 0), width=4)
        d.text((o['x0'], o['y1'] + 8), o['ch'], fill=(0, 0, 255), font_size=48)
        d.line((o['x0'], o['base'], o['x1'], o['base']), fill=(0, 160, 0), width=3)
    im.resize((im.width // 4, im.height // 4)).save(path)


if __name__ == '__main__':
    os.makedirs(BUILD, exist_ok=True)
    for face in [a for a in sys.argv[1:] if a in S.FACES] or S.FACES:
        data = read(face)
        pickle.dump(data, open(os.path.join(BUILD, f'read-{face}.pkl'), 'wb'))
        contact(face, data, os.path.join(BUILD, f'read-{face}.png'))
        print(f'{face}: {len(data["occ"])} prints of {len(set(o["ch"] for o in data["occ"]))} characters in '
              f'{len(data["lines"])} lines')
