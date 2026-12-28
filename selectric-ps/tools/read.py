"""Read each face's characters off the scans, and fit the faces' widths in 1/60-inch units.

    python3 tools/read.py [Arcadia Boldface ...]   ->  build/occ-<Face>.pkl, build/widths.json

Each line's ink is cut into groups (a character's pieces: an i's dot, a %'s circles, put together where they
overlap in x, after an italic's slant is taken out).  The page of the Electronic 50 is read first, by counting:
a word's groups are its letters.  Within a word, the distance between two neighbours' centres is half the sum
of their widths plus the difference of their offsets in their cells; all the neighbour pairs of a face give a
least-squares fit of the widths, which are then rounded to whole units.  With the widths known, the
System/2000 catalogue's lines (whose signs are not always all there) are read by matching each group to the
character whose cell it falls in, and their pairs join the fit.

Every occurrence keeps its ink, its place in the scan, the left edge of its cell and the baseline under it.
"""
import sys, os, json, pickle, unicodedata, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sources as S

ROOT = os.path.join(HERE, '..')
SCANS = os.path.join(ROOT, 'scans')
BUILD = os.path.join(ROOT, 'build')
UNIT = S.WHEEL_DPI / 60                 # the page's pixels to the 1/60-inch unit
BASE = set('abdefhiklmnrtuvxzABDEFHIKLMNPRTUVXZ1247[]!?')    # flat feet on the baseline
MINAREA = 60                            # specks smaller than this (px) are dropped
LAM = 0.3                               # weight that keeps the offsets small in the fit

_gray = {}
def gray(name):
    if name not in _gray:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        _gray[name] = np.asarray(Image.open(os.path.join(SCANS, name)).convert('L'))
    return _gray[name]


def ink_of(scan, box):
    x0, y0, x1, y1 = box
    return 1.0 - gray(scan)[y0:y1, x0:x1].astype(np.float32) / 255


def groups(ink, t):
    """the line's characters as groups of components: [dict(l, r (slant-corrected x), ys, xs (pixels))]"""
    m = (ink > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    big = [i for i in range(1, n) if st[i][4] >= MINAREA]
    # the slant is taken out about the line's baseline, roughly: the bottom of most of the ink
    feet = [st[i][1] + st[i][3] for i in big if st[i][3] > 0.4 * max(st[j][3] for j in big)]
    yb = float(np.median(feet)) if feet else ink.shape[0] / 2
    comps = []
    for i in big:
        ys, xs = np.nonzero(lab[st[i][1]:st[i][1] + st[i][3], st[i][0]:st[i][0] + st[i][2]] == i)
        ys = ys + st[i][1]; xs = xs + st[i][0]
        xx = xs + (ys - yb) * t
        comps.append(dict(l=float(xx.min()), r=float(xx.max()) + 1, ys=ys, xs=xs, a=len(xs)))
    comps.sort(key=lambda c: (c['l'] + c['r']) / 2)
    out = []
    for c in comps:
        merged = False
        for g in out[-3:]:
            ov = min(g['r'], c['r']) - max(g['l'], c['l'])
            if ov > 0.5 * min(g['r'] - g['l'], c['r'] - c['l']):
                g['l'] = min(g['l'], c['l']); g['r'] = max(g['r'], c['r'])
                g['ys'] = np.concatenate([g['ys'], c['ys']]); g['xs'] = np.concatenate([g['xs'], c['xs']])
                g['a'] += c['a']; merged = True; break
        if not merged: out.append(dict(c))
    out.sort(key=lambda g: (g['l'] + g['r']) / 2)
    for g in out: g['c'] = (g['l'] + g['r']) / 2
    return out, yb


def slant_of(scan, box):
    """an italic line's slant: the shear that makes its ink's column profile sharpest"""
    ink = ink_of(scan, box) > 0.5
    ys, xs = np.nonzero(ink)
    best = None
    for deg in np.arange(0, 22.01, 0.5):
        t = np.tan(np.radians(deg))
        h = np.bincount(np.round(xs + (ys - ys.mean()) * t - xs.min() + 200).astype(int))
        s = float((h.astype(float) ** 2).sum())
        if best is None or s > best[0]: best = (s, deg)
    return best[1]


def tokens(text):
    """the line's words, each a list of characters; a character in MULTI stands for several groups"""
    return [list(w) for w in text.split(' ')]


def count_match(gs, text):
    """assign groups to characters by counting, word by word; words whose count is off are skipped"""
    words = tokens(text)
    if len(words) > 1:
        gaps = sorted(range(len(gs) - 1), key=lambda i: -(gs[i + 1]['l'] - gs[i]['r']))[:len(words) - 1]
        cuts = sorted(gaps)
        parts, s = [], 0
        for c in cuts: parts.append(gs[s:c + 1]); s = c + 1
        parts.append(gs[s:])
    else: parts = [gs]
    out = []
    for wi, (w, g) in enumerate(zip(words, parts)):
        need = sum(S.MULTI.get(ch, 1) for ch in w)
        if need != len(g):
            print(f'    skipped {"".join(w)!r}: {len(g)} groups for {need}', file=sys.stderr); continue
        k = 0
        for ci, ch in enumerate(w):
            n = S.MULTI.get(ch, 1)
            out.append((wi, ci, ch, merge(g[k:k + n]))); k += n
    return out


def merge(gs):
    if len(gs) == 1: return gs[0]
    return dict(l=min(g['l'] for g in gs), r=max(g['r'] for g in gs), c=(min(g['l'] for g in gs) + max(g['r'] for g in gs)) / 2,
                ys=np.concatenate([g['ys'] for g in gs]), xs=np.concatenate([g['xs'] for g in gs]), a=sum(g['a'] for g in gs))


def align_match(gs, text, widths, offs, ppu=None):
    """assign groups to the characters of a line typed without spaces, by the widths.  The line's scale (unless
    given) and origin are searched for: those that put the most groups near their characters' centres; then
    fitted to those groups.  A group is kept if it falls well inside one cell, and is the only one there (a
    group across two cells is two characters touching, and is left out)"""
    chars = [ch for ch in text if ch != ' ']
    w = np.array([widths[ch] for ch in chars], float)
    left = np.concatenate([[0], np.cumsum(w)[:-1]])
    pred = left + w / 2 + np.array([offs.get(ch, 0.0) for ch in chars])
    cs = np.array([g['c'] for g in gs])
    def score(scale, orig):
        at = (cs - orig) / scale
        d = np.abs(at[:, None] - pred[None, :]).min(1)
        j = np.abs(at[:, None] - pred[None, :]).argmin(1)
        return int((d < 0.2 * w[j]).sum())
    best = None
    for scale in ([ppu] if ppu else np.arange(17.0, 28.0, 0.05)):
        for gi in range(min(3, len(gs))):
            for ci in range(min(4, len(chars))):
                orig = cs[gi] - pred[ci] * scale
                sc = score(scale, orig)
                if best is None or sc > best[0]: best = (sc, scale, orig)
    _, scale, orig = best
    for _ in range(4):
        at = (cs - orig) / scale
        idx = [int(np.argmin(np.abs(pred - a))) for a in at]
        good = [(i, j) for i, j in enumerate(idx) if abs(at[i] - pred[j]) < 0.25 * w[j] and idx.count(j) == 1]
        if len(good) < 6: return [], None
        if ppu:
            orig = float(np.mean([cs[i] - pred[j] * scale for i, j in good]))
        else:
            A = np.array([[pred[j], 1] for _, j in good]); b = np.array([cs[i] for i, _ in good])
            (scale, orig), *_ = np.linalg.lstsq(A, b, rcond=None)
    at = (cs - orig) / scale
    out = []
    for i, g in enumerate(gs):
        j = int(np.argmin(np.abs(pred - at[i])))
        lo, hi = left[j], left[j] + w[j]
        gl, gr = (g['l'] - orig) / scale, (g['r'] - orig) / scale
        if abs(at[i] - pred[j]) < 0.25 * w[j] and gl > lo - 0.6 * w[j] and gr < hi + 0.6 * w[j]:
            out.append((0, j, chars[j], g))
    seen = {}
    for o in out: seen[o[1]] = seen.get(o[1], 0) + 1
    return [o for o in out if seen[o[1]] == 1], float(scale)


def one_missing(gs, text, widths, ppu):
    """a line one group short (a character that didn't print, or two that touch): the character left out is
    the one whose leaving out best fits the distances between the groups to the widths"""
    best = None
    for k in range(len(text)):
        t = text[:k] + text[k + 1:]
        if sum(S.MULTI.get(c, 1) for c in t) != len(gs): continue
        items = count_match(gs, t)
        # the distances, with the left-out character's width added where it was
        cs = [it[3]['c'] / ppu for it in items]
        miss = 0.0
        for i in range(len(items) - 1):
            a, b = items[i][2], items[i + 1][2]
            pred = (widths[a] + widths[b]) / 2 + (widths[text[k]] if i + 1 == k else 0)
            miss += (cs[i + 1] - cs[i] - pred) ** 2
        if best is None or miss < best[0]: best = (miss, k, items)
    if best is None: return []
    _, k, items = best
    # the characters' places in the full line (the cells after the missing one move up by one)
    return [(0, ci + (ci >= k), ch, g) for _, ci, ch, g in items]


def line_scale(items, widths, offs):
    """a line's pixels to the unit, from its neighbours' distances"""
    prs = pairs_of(items)
    pred = np.array([(widths[a] + widths[b]) / 2 + offs.get(b, 0) - offs.get(a, 0) for a, b, _ in prs])
    d = np.array([x for *_, x in prs])
    return float((d * pred).sum() / (pred * pred).sum())


def pairs_of(line_occ):
    """(a, b, distance in px) for neighbours in a word"""
    out = []
    by = {}
    for wi, ci, ch, g in line_occ: by[(wi, ci)] = (ch, g)
    for (wi, ci), (ch, g) in by.items():
        if (wi, ci + 1) in by:
            ch2, g2 = by[(wi, ci + 1)]
            out.append((ch, ch2, g2['c'] - g['c']))
    return out


DIGITS = '0123456789'


def key(ch):
    """the width a character shares: the figures all have one, for setting tables"""
    return '0' if ch in DIGITS else ch


def solve(pairs, prior=None, lam_prior=0.0):
    """the widths (shared by all faces) and each face's offsets, in units, from pairs [(face, a, b, d units)]
    and per-face guesses prior[face][ch]"""
    ws = sorted({key(c) for p in pairs for c in p[1:3]})
    os_ = sorted({(p[0], c) for p in pairs for c in p[1:3]})
    iw = {c: i for i, c in enumerate(ws)}; N = len(ws)
    io = {fc: N + i for i, fc in enumerate(os_)}
    A, b = [], []
    for f, p, q, d in pairs:
        r = np.zeros(N + len(os_)); r[iw[key(p)]] += .5; r[iw[key(q)]] += .5
        r[io[(f, q)]] += 1; r[io[(f, p)]] -= 1; A.append(r); b.append(d)
    for fc, i in io.items():
        r = np.zeros(N + len(os_)); r[i] = LAM; A.append(r); b.append(0)
    for f, pr in (prior or {}).items():
        for c, v in pr.items():
            if key(c) in iw:
                r = np.zeros(N + len(os_)); r[iw[key(c)]] = lam_prior; A.append(r); b.append(lam_prior * v)
    x, *_ = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)
    chars = {c for p in pairs for c in p[1:3]}
    w = {c: float(x[iw[key(c)]]) for c in chars}
    off = {}
    for (f, c), i in io.items(): off.setdefault(f, {})[c] = float(x[i])
    cnt = {c: sum(c in p[1:3] for p in pairs) for c in chars}
    return w, off, cnt


PRIOR = 0.4        # weight of the ink-width guess at each width, against a pair's distance's weight of 1


def ink_prior(lines, ppu=UNIT):
    """a guess at each character's width from its ink: the ink's width plus the margin of the letters whose
    widths the pairs fix well (those seen in many contexts).  A run of characters seen only side by side in one
    order (the alphabets, the signs) fixes only the sums of neighbours' widths: without the guess, their widths
    could alternate up and down along the run"""
    ink = {}
    for L in lines:
        if L.scan != S.WHEEL or not L.items: continue
        for _, _, ch, g in L.items: ink.setdefault(ch, []).append((g['r'] - g['l']) / ppu)
    return {c: float(np.median(v)) for c, v in ink.items()}


def feet(items):
    return np.array([((g['xs'].min() + g['xs'].max()) / 2, g['ys'].max() + 1) for _, _, ch, g in items
                     if ch in BASE])


def tilt(items):
    """the slope of a long line's feet (robustly), or None"""
    P = feet(items)
    if len(P) < 10: return None
    keep = np.ones(len(P), bool)
    for _ in range(3):
        a, c = np.polyfit(P[keep, 0], P[keep, 1], 1)
        res = P[:, 1] - (a * P[:, 0] + c)
        keep = np.abs(res) < max(4.0, 2.5 * np.median(np.abs(res[keep])))
    return float(a)


def baseline(items, slope=0.0):
    """the line's baseline y at each x: a line at the scan's tilt (measured on its long lines: the page is
    turned a little) through the feet of its flat-footed characters"""
    P = feet(items)
    if len(P) < 2:
        y = float(np.median([g['ys'].max() + 1 for *_, g in items])); return lambda x: y + slope * x
    keep = np.ones(len(P), bool)
    for _ in range(3):
        c = float(np.median(P[keep, 1] - slope * P[keep, 0]))
        res = P[:, 1] - (slope * P[:, 0] + c)
        keep = np.abs(res) < max(4.0, 2.5 * np.median(np.abs(res[keep])))
    return lambda x: slope * x + c


def _word_occs(ink, its, ppu, widths, offs, base, t, yb, x0b, y0b, scan, lid, wi):
    """each assigned group of a word as an occurrence: its ink (other groups masked out), the left edge of its
    cell (the word's origin fitted to all its characters, plus the widths before it) and the baseline under it,
    in pixels of the scan"""
    its = sorted(its)
    text = TEXT_OF[(scan, lid, wi)]
    if any(ch not in widths for ch in text): return []
    cum = np.concatenate([[0], np.cumsum([widths[ch] for ch in text])])
    est = [g['c'] / ppu - (cum[ci] + widths[ch] / 2 + offs.get(ch, 0.0)) for ci, ch, g in its]
    orig = float(np.median(est))
    out = []
    H, W = ink.shape
    for ci, ch, g in its:
        cell_l = (orig + cum[ci]) * ppu                   # slant-corrected x, at the rough baseline yb
        xc = (g['xs'].min() + g['xs'].max()) / 2
        b = base(xc)
        cell_l_true = cell_l - (b - yb) * t               # the same edge, at the fitted baseline
        m = np.zeros(ink.shape, np.uint8); m[g['ys'], g['xs']] = 1
        m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        ys, xs = np.nonzero(m)
        X0, X1, Y0, Y1 = max(xs.min() - 2, 0), min(xs.max() + 3, W), max(ys.min() - 2, 0), min(ys.max() + 3, H)
        im = np.where(m[Y0:Y1, X0:X1] > 0, ink[Y0:Y1, X0:X1], 0).astype(np.float32)
        out.append(dict(ch=ch, scan=scan, line=lid, ink=im, X0=X0 + x0b, Y0=Y0 + y0b, x0=cell_l_true + x0b,
                        base=b + y0b, k=100.0 / ppu, slant=t,
                        w=float(g['xs'].max() - g['xs'].min() + 1), top=float(g['ys'].min() + y0b),
                        bottom=float(g['ys'].max() + 1 + y0b)))
    return out


class Line:
    def __init__(self, face, lid, scan, box, text, t):
        self.face, self.lid, self.scan, self.box, self.text, self.t = face, lid, scan, box, text, t
        self.gs, self.yb = groups(ink_of(scan, box), t)
        self.items, self.ppu = None, (UNIT if scan == S.WHEEL else None)
        if scan == S.WHEEL:
            self.items = count_match(self.gs, text)
            # a line of signs that doesn't count out is read by the widths, once they are known
            if ' ' not in text and len(self.items) < len(text): self.items = None
        self.words = text.split(' ') if self.items is not None else [text.replace(' ', '')]

    def pairs(self):
        if not self.items or not self.ppu: return []
        return [(self.face, a, b, d / self.ppu) for a, b, d in pairs_of(self.items)]


def slant(face):
    if face not in S.ITALIC: return 0.0
    # the slant of the face's first line: its page's paragraph, or the catalogue's capitals
    return float(slant_of(*S.lines(face)[0][:2]))


def margins(w, cnt, ink):
    """each face's guess at the widths: its characters' ink widths plus the median margin of its letters seen
    in many contexts"""
    out = {}
    for f, iv in ink.items():
        well = [w[c] - iv[c] for c in iv if c in w and cnt.get(c, 0) >= 8 and c.isalpha()]
        m = float(np.median(well)) if well else 1.0
        out[f] = {c: v + m for c, v in iv.items()}
    return out


def read_all(faces):
    lines = {}
    slants = {}
    for f in faces:
        slants[f] = slant(f); t = np.tan(np.radians(slants[f]))
        lines[f] = [Line(f, lid, scan, box, text, t) for lid, (scan, box, text) in enumerate(S.lines(f))]
    # 1. the Electronic 50's page, read by counting
    pairs = [p for f in faces for L in lines[f] for p in L.pairs()]
    ink = {f: ink_prior(lines[f]) for f in faces}
    w, off, cnt = solve(pairs)
    w, off, cnt = solve(pairs, margins(w, cnt, ink), PRIOR)
    # the page's scale, from its dpi, is a little off (the page was reproduced, not typed on): the scale that
    # puts the widths of the characters seen most nearest whole units
    many = [c for c in w if cnt[c] >= 10]
    def miss(s): return sum(cnt[c] * (s * w[c] - round(s * w[c])) ** 2 for c in many)
    s = min(np.arange(0.97, 1.03, 0.001), key=miss)
    for f in faces:
        for L in lines[f]:
            if L.scan == S.WHEEL: L.ppu = UNIT / s
    ink = {f: {c: v / s for c, v in iv.items()} for f, iv in ink.items()}
    pairs = [p for f in faces for L in lines[f] for p in L.pairs()]
    w, off, cnt = solve(pairs, margins(w, cnt, ink), PRIOR)
    print(f'the page: {UNIT / s:.2f} px to the unit ({60 * UNIT / s:.1f} dpi)')
    # 2. the rest (the catalogue's lines, and lines of signs that didn't count out), read by the widths
    for _ in range(2):
        wi = {c: float(round(v)) for c, v in w.items()}
        for f in faces:
            for L in lines[f]:
                if L.items is not None and L.scan == S.WHEEL and L.words != [L.text.replace(' ', '')]: continue
                if L.scan == S.WHEEL and L.items is not None and ' ' not in L.text and \
                        len(L.items) == len(L.text): continue
                text = L.text.replace(' ', '')
                known = {c: wi[c] for c in text if c in wi}
                if len(known) < len(text):
                    # a character in no other line: its ink's width, plus a margin, as a guess
                    # (an accented capital's, its letter's: Ñ's is N's)
                    for c in text:
                        if c in known: continue
                        b = unicodedata.normalize('NFD', c)[0]
                        known[c] = wi[b] if b in wi else float(round(np.median(
                            [g['r'] - g['l'] for g in L.gs]) / (L.ppu or 20) + 1))
                # one group to each character: read by counting (the scale fitted to it); else by the widths
                need = sum(S.MULTI.get(c, 1) for c in text)
                if len(L.gs) == need:
                    L.items = count_match(L.gs, text)
                    if L.scan != S.WHEEL: L.ppu = line_scale(L.items, known, off.get(f, {}))
                elif len(L.gs) == need - 1 and L.ppu:
                    L.items = one_missing(L.gs, text, known, L.ppu)
                else:
                    L.items, sc = align_match(L.gs, text, known, off.get(f, {}), L.ppu)
                    if L.scan != S.WHEEL: L.ppu = sc
        pairs = [p for f in faces for L in lines[f] for p in L.pairs()]
        w, off, cnt = solve(pairs, margins(w, cnt, ink), PRIOR)
    wi = {c: int(round(v)) for c, v in w.items()}
    return lines, slants, wi, w, off, cnt


TEXT_OF = {}


TILT = {}


def occurrences(f, lines, wi, off):
    occs = []
    for L in lines:
        if not L.items or not L.ppu: continue
        for k, wd in enumerate(L.words): TEXT_OF[(L.scan, L.lid, k)] = wd
        by_word = {}
        for it in L.items: by_word.setdefault(it[0], []).append(it[1:])
        ink = ink_of(L.scan, L.box); base = baseline(L.items, TILT.get(L.scan, 0.0))
        for k, its in by_word.items():
            occs += _word_occs(ink, its, L.ppu, wi, off.get(f, {}), base, L.t, L.yb, L.box[0], L.box[1],
                               L.scan, L.lid, k)
    return occs


def space_of(lines, wi, off):
    """the word space, in units: the paragraph's gaps between one word's last cell and the next's first"""
    gaps = []
    for L in lines:
        if L.scan != S.WHEEL or ' ' not in L.text or not L.items: continue
        origs = {}
        for k, ci, ch, g in L.items:
            word = L.words[k]
            if any(c not in wi for c in word): continue
            cum = sum(wi[c] for c in word[:ci])
            origs.setdefault(k, []).append(g['c'] / L.ppu - (cum + wi[ch] / 2 + off.get(ch, 0)))
        for k in range(len(L.words) - 1):
            if k in origs and k + 1 in origs:
                gaps.append(np.median(origs[k + 1]) - np.median(origs[k]) - sum(wi[c] for c in L.words[k]))
    return float(np.median(gaps)) if gaps else None


if __name__ == '__main__':
    os.makedirs(BUILD, exist_ok=True)
    faces = S.FACES
    lines, slants, wi, w, off, cnt = read_all(faces)
    print('widths:', ' '.join(f'{c}{wi[c]}' for c in sorted(wi)))
    print('raw:   ', ' '.join(f'{c}{w[c]:.2f}' for c in sorted(w) if abs(w[c] - round(w[c])) > 0.3))
    ppu = next(L.ppu for f in faces for L in lines[f] if L.scan == S.WHEEL)
    for scan in {L.scan for f in faces for L in lines[f]}:
        ts = [t for f in faces for L in lines[f] if L.scan == scan and L.items and ' ' in L.text
              for t in [tilt(L.items)] if t is not None]
        ts = ts or [t for f in faces for L in lines[f] if L.scan == scan and L.items for t in [tilt(L.items)]
                    if t is not None]
        TILT[scan] = float(np.median(ts)) if ts else 0.0
        print(f'{scan}: turned {np.degrees(np.arctan(TILT[scan])):+.2f} degrees')
    out = dict(widths=wi, raw=w, counts=cnt, ppu=ppu, faces={})
    for f in faces:
        occs = occurrences(f, lines[f], wi, off)
        sp = space_of(lines[f], wi, off.get(f, {}))
        sp = int(round(sp)) if sp else None
        pickle.dump(dict(occ=occs, widths=wi, slant=slants[f], space=sp), open(os.path.join(BUILD, f'occ-{f}.pkl'), 'wb'))
        n = {}
        for o in occs: n[o['ch']] = n.get(o['ch'], 0) + 1
        ppus = [round(L.ppu, 2) if L.ppu else None for L in lines[f] if L.scan != S.WHEEL]
        print(f'{f}: slant {slants[f]:.1f}, {len(occs)} prints of {len(n)} characters; space {sp}; catalogue px/unit {ppus}')
        out['faces'][f] = dict(slant=slants[f], space=sp, catalogue=ppus,
                               offsets=off.get(f, {}), prints=n)
    json.dump(out, open(os.path.join(BUILD, 'widths.json'), 'w'), indent=1, ensure_ascii=False)
