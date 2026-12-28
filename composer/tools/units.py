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
from sources import FACES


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
             and not b['start']]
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
    margin = float(np.median([s0[ix[c]] - inkw[k] for k in lkeys for c in [k[1]]
                              if c.islower() and seen[c] >= 10]))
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


# the figures are tabular, 6 units each: in every print of the figures' line, the neighbours are 6.0 units apart
# on average (a 1, narrower, centred in its 6 units, sits further from the figure before it)
FIXED = {c: 6 for c in '0123456789'}


DPI = 600                   # the scans' resolution
ESCAPEMENT = {7: 96, 8: 96, 9: 84, 10: 84, 11: 72, 12: 72}    # units to the inch, by point size
# The Composer's escapement is mechanical, by the key: a key moves the carriage on by its own number of units,
# whatever element is on the machine, so every style prints the same widths (the Medium, Bold and both italics'
# lower case agree to a hundredth of a unit). The widths are fitted from all four styles at once
SHARED = {f: ['PressRoman', 'PressRomanBold', 'PressRomanItalic', 'PressRomanBoldItalic']
          for f in ['PressRoman', 'PressRomanBold', 'PressRomanItalic', 'PressRomanBoldItalic']}


def in_units(occ):
    """the occurrences with their positions and widths in units of their own size"""
    out = []
    for o in occ:
        u = DPI / ESCAPEMENT[o['size']]
        out.append(dict(o, x0=o['x0'] / u, x1=o['x1'] / u))
    return out


def widths(face):
    """{char: width in whole units}, and {char: the fit's width, before rounding}: fitted from every size of
    every style that shares the face's widths, each print's line kept apart"""
    occ = []
    for k, f in enumerate(SHARED[face]):
        o = pickle.load(open(os.path.join(ROOT, 'build', f'occ-{f}.pkl'), 'rb'))
        occ += [dict(x, block=(k, x['block']), style=f) for x in in_units(o)]
    res, rms = fit(occ); res.pop('_left')
    return {c: int(round(w)) for c, (w, l, k) in res.items()}, {c: w for c, (w, l, k) in res.items()}, rms


def bearings(face, W):
    """{char: left side bearing in units}, at the face's own size, its widths W fixed: from its own prints there,
    a character's pairs give l_b - l_a = d - w_a; held weakly to its ink centred in its width"""
    size = FACES[face][0]
    occ = [o for o in in_units(pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb')))
           if o['size'] == size]
    chars = sorted(W); ix = {c: i for i, c in enumerate(chars)}; n = len(chars)
    inkw = {c: float(np.median([o['x1'] - o['x0'] for o in occ if o['char'] == c])) for c in chars
            if any(o['char'] == c for o in occ)}
    rows, rhs = [], []
    for a, b in zip(occ, occ[1:]):
        if (a['block'], a['line']) != (b['block'], b['line']) or b['start']: continue
        r = np.zeros(n); r[ix[b['char']]] += 1; r[ix[a['char']]] -= 1
        rows.append(r); rhs.append(b['x0'] - a['x0'] - W[a['char']])
    for c in chars:
        r = np.zeros(n); r[ix[c]] = 0.3; rows.append(r); rhs.append(0.3 * (W[c] - inkw.get(c, W[c] * 0.8)) / 2)
    sol = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]
    return {c: float(sol[ix[c]]) for c in chars}


if __name__ == '__main__':
    for face in [a for a in sys.argv[1:] if a in FACES] or list(FACES):
        W, raw, rms = widths(face)
        L = bearings(face, W)
        json.dump(dict(dpi=DPI, escapement=ESCAPEMENT[FACES[face][0]], widths=W, left=L),
                  open(os.path.join(ROOT, 'build', f'units-{face}.json'), 'w'), ensure_ascii=False, indent=1)
        near = ' '.join(f'{c}{raw[c]:.2f}' for c in sorted(raw) if abs(raw[c] - round(raw[c])) > 0.3)
        print(f'{face}: pair fit {rms:.2f} units rms; widths near a half unit: {near or "none"}')
