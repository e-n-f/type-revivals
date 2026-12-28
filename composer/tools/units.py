"""Each character's width and left side bearing, fitted from where it prints beside its neighbours: build/units-<Face>.json.

    python3 tools/units.py [Face ...]

Within a word, the Composer sets each character at the pen and moves the pen on by the character's width, a whole
number of units. So between two neighbours a, b the distance from a's ink's left edge to b's is a's width plus
the difference of their left side bearings: d = w_a + l_b - l_a. All the neighbour pairs of a face give a
least-squares fit of every w and l (the l up to a constant, which is fixed by setting the left and right side
bearings of n equal). The unit is the size, in scan pixels, that makes the widths most nearly whole numbers of
units from 3 to 9, and each width is rounded to it. A character seen in no pair (Z, z and @ end the character
set's lines) takes its width from its ink and the face's typical side bearings.
"""
import os, sys, json, pickle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
from sources import FACES, INFO, escapement


def fit(occ, prior=0.3):
    """{char: (width, left side bearing, pairs seen)}, and the pair fit's rms. Widths are a character's; side
    bearings its and its style's (o['style']: the styles share widths but not bearings). A character seen in few
    pairs (most signs print once, in the character set's line, where a pair fixes only its width plus its
    neighbour's side bearing) is held weakly (prior) to side bearings like the face's: half its typical margin
    each side of its ink"""
    chars = sorted(set(o['char'] for o in occ)); ix = {c: i for i, c in enumerate(chars)}; n = len(chars)
    lkeys = sorted(set((o.get('style', ''), o['char']) for o in occ)); lx = {k: n + i for i, k in enumerate(lkeys)}
    N = n + len(lkeys)
    L = lambda o: lx[(o.get('style', ''), o['char'])]
    inkw = {}
    for k in lkeys:
        inkw[k] = float(np.median([o['x1'] - o['x0'] for o in occ if (o.get('style', ''), o['char']) == k]))
    pairs = [(a, b) for a, b in zip(occ, occ[1:]) if (a['block'], a['line']) == (b['block'], b['line'])
             and not b['start'] and ord(a['char']) < 0xE000 and ord(b['char']) < 0xE000]   # (not the unnamed)
    rows, rhs = [], []
    for a, b in pairs:
        r = np.zeros(N); r[ix[a['char']]] += 1; r[L(b)] += 1; r[L(a)] -= 1
        rows.append(r); rhs.append(b['x0'] - a['x0'])
    seen = {c: 0 for c in chars}
    for a, b in pairs: seen[a['char']] += 1
    A0, y0 = np.array(rows), np.array(rhs, float)
    # the face's typical margin (both sides together), from the lower case seen in many pairs: a first fit
    # with no prior gives their widths
    s0 = np.linalg.lstsq(np.vstack([A0, 1e-3 * np.c_[np.zeros((len(lkeys), n)), np.eye(len(lkeys))]]),
                         np.r_[y0, np.zeros(len(lkeys))], rcond=None)[0]
    # (Copperplate Gothic has no lower case: its capitals)
    lower = [k for k in lkeys if k[1].islower() and seen[k[1]] >= 10] or \
            [k for k in lkeys if k[1].isupper() and seen[k[1]] >= 10]
    margin = float(np.median([s0[ix[k[1]]] - inkw[k] for k in lower]))
    P, py = [], []
    for k in lkeys:     # l = margin / 2, and w - l - ink = margin / 2
        c = k[1]
        r = np.zeros(N); r[lx[k]] = prior; P.append(r); py.append(prior * margin / 2)
        r = np.zeros(N); r[ix[c]] = prior; r[lx[k]] = -prior; P.append(r); py.append(prior * (inkw[k] + margin / 2))
    for c in FIXED:     # widths known otherwise
        if c in ix:
            r = np.zeros(N); r[ix[c]] = 100; P.append(r); py.append(100 * FIXED[c])
    A, y = np.vstack([A0, P]), np.r_[y0, py]
    sol = np.linalg.lstsq(A, y, rcond=None)[0]
    resid = A0 @ sol - y0
    out = {c: (float(sol[ix[c]]), None, seen[c]) for c in chars}
    out['_left'] = {k: float(sol[lx[k]]) for k in lkeys}
    return out, float(np.sqrt(np.mean(resid ** 2)))


# widths known otherwise: the figures are tabular (6 units in most faces: in every print of Press Roman's
# figures' line, the neighbours are 6.0 units apart on average; a 1, narrower, centred in its 6 units, sits
# further from the figure before it), all as wide as their freely fitted widths' mean
FIXED = {}


DPI = 600                   # the scans' resolution
# The Composer's escapement is mechanical, by the key: a key moves the carriage on by its own number of units,
# whatever element is on the machine, so every style prints the same widths (the Medium, Bold and both italics'
# lower case agree to a hundredth of a unit), and so does every typeface: fitted apart, all eleven give the
# same lower case and figures, and their capitals and signs, which come mostly from the character sets (where
# each always has the same neighbours, so that its width trades against their bearings), scatter about one
# table that fits every typeface as well as its own does. The widths are fitted from all of them at once, but
# Copperplate Gothic's, whose element has a keyboard of its own
SHARED = {f: [g for g in FACES if (INFO[g][0] == 'CG') == (INFO[f][0] == 'CG')] for f in FACES}
_WIDTHS = {}


def in_units(occ, face):
    """the occurrences with their positions and widths in units of their own size"""
    out = []
    for o in occ:
        u = DPI / escapement(INFO[face][0], o['size'])
        out.append(dict(o, x0=o['x0'] / u, x1=o['x1'] / u))
    return out


def widths(face):
    """{char: width in whole units}, and {char: the fit's width, before rounding}: fitted from every size of
    every style that shares the face's widths, each print's line kept apart"""
    key = tuple(SHARED[face])
    if key in _WIDTHS: return _WIDTHS[key]
    occ = []
    for k, f in enumerate(SHARED[face]):
        o = pickle.load(open(os.path.join(ROOT, 'build', f'occ-{f}.pkl'), 'rb'))
        occ += [dict(x, block=(k, x['block']), style=f) for x in in_units(o, f)]
    # the figures are tabular: all as wide as their mean, fitted freely first
    FIXED.clear()
    res, rms = fit(occ); res.pop('_left')
    figs = [res[c][0] for c in '0123456789' if c in res]
    if len(figs) == 10:
        FIXED.update({c: int(round(np.mean(figs))) for c in '0123456789'})
        res, rms = fit(occ); res.pop('_left')
    _WIDTHS[key] = {c: int(round(w)) for c, (w, l, k) in res.items()}, {c: w for c, (w, l, k) in res.items()}, rms
    return _WIDTHS[key]


def bearings(face, W):
    """{char: left side bearing in units}, at the face's own size, its widths W fixed: from its own prints there,
    a character's pairs give l_b - l_a = d - w_a; held weakly to its ink centred in its width"""
    size = FACES[face][0]
    allocc = in_units(pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb')), face)
    occ = [o for o in allocc if o['size'] == size]
    chars = sorted(W); ix = {c: i for i, c in enumerate(chars)}; n = len(chars)
    inkw = {c: float(np.median([o['x1'] - o['x0'] for o in occ if o['char'] == c])) for c in chars
            if any(o['char'] == c for o in occ)}
    # a character not printed at the face's own size: its ink at another, scaled by the sizes (the type is
    # the same drawing at every size) and the units (each size's own)
    for c in chars:
        if c in inkw: continue
        v = [(o['x1'] - o['x0']) * size / o['size'] * escapement(INFO[face][0], size) / escapement(INFO[face][0], o['size'])
             for o in allocc if o['char'] == c]
        if v: inkw[c] = float(np.median(v))
    rows, rhs = [], []
    for a, b in zip(occ, occ[1:]):
        if (a['block'], a['line']) != (b['block'], b['line']) or b['start']: continue
        r = np.zeros(n); r[ix[b['char']]] += 1; r[ix[a['char']]] -= 1
        rows.append(r); rhs.append(b['x0'] - a['x0'] - W[a['char']])
    for c in chars:
        r = np.zeros(n); r[ix[c]] = 0.3; rows.append(r); rhs.append(0.3 * (W[c] - inkw.get(c, W[c] * 0.8)) / 2)
    sol = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]
    return {c: float(sol[ix[c]]) for c in chars}


# a character whose bearing its prints mislead: centred as in a sibling face instead. (Journal Roman Italic's
# w: its 11-point prints stand a quarter unit right of where its 8- and 10-point prints and Bold Italic's do,
# and it shifts visibly between the two)
CENTRE_AS = {('JournalRomanItalic', 'w'): 'JournalRomanBoldItalic'}


def ink_width(face, ch):
    """a character's median ink width in units, at the face's own size"""
    occ = in_units(pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb')), face)
    return float(np.median([o['x1'] - o['x0'] for o in occ if o['char'] == ch and o['size'] == FACES[face][0]]))


def centre_as(face, W, L):
    for (f, ch), other in CENTRE_AS.items():
        if f == face:
            L[ch] = bearings(other, W)[ch] + (ink_width(other, ch) - ink_width(face, ch)) / 2
    return L


def space(face, W, L):
    """the word space, in units: between words, from the pen after one to the pen at the next. The specimens
    are justified, which only widens the spaces, so a line's mean space is the nominal one or more: the
    narrowest lines' mean"""
    size = FACES[face][0]
    occ = [o for o in in_units(pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb')), face)
           if o['size'] == size]
    per = {}
    for a, b in zip(occ, occ[1:]):
        if (a['block'], a['line'] // 1000) != (b['block'], b['line'] // 1000) or not b['start']: continue
        if a['line'] != b['line'] or a['char'] not in W or b['char'] not in W: continue
        d = (b['x0'] - L[b['char']]) - (a['x0'] - L[a['char']] + W[a['char']])
        per.setdefault((a['block'], a['line']), []).append(d)
    means = sorted(np.mean(v) for v in per.values() if len(v) >= 3)
    return float(np.mean(means[:3])) if means else None


if __name__ == '__main__':
    for face in [a for a in sys.argv[1:] if a in FACES] or list(FACES):
        W, raw, rms = widths(face)
        L = centre_as(face, W, bearings(face, W))
        sp = space(face, W, L)
        json.dump(dict(dpi=DPI, escapement=escapement(INFO[face][0], FACES[face][0]), widths=W, left=L, space=sp),
                  open(os.path.join(ROOT, 'build', f'units-{face}.json'), 'w'), ensure_ascii=False, indent=1)
        near = ' '.join(f'{c}{raw[c]:.2f}' for c in sorted(raw) if abs(raw[c] - round(raw[c])) > 0.3)
        fig = ' '.join(f'{raw[c]:.2f}' for c in '0123456789' if c in raw)
        print(f'{face}: pair fit {rms:.2f} units rms; space {sp:.2f}; widths near a half unit: {near or "none"}')
