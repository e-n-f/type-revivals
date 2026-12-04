"""Side bearings from the gaps between letters set solid in the specimens.

Metal type has no kerning: two sorts set side by side leave a gap between their inks of
exactly  rsb(left) + lsb(right).  Every adjacent pair in the type lists' solid runs and
in the display lines (12-48 p, scaled to font units by the letters' own widths) is one
equation; a per-line tracking term absorbs any letterspacing of a line, and a weak prior
(lsb = rsb, and towards a typical value) fixes what the sums alone leave free.

    python3 tools/spacing.py [-v]  ->  build/spacing-<Style>.json
"""
import sys, os, json, pickle, itertools, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'common'))
from segment import load, components, group, bbox
from sheets import SHEETS, DISPLAY, STYLES, runs

ROOT = os.path.join(os.path.dirname(__file__), '..')
BUILD = os.path.join(ROOT, 'build')
LIGS = ['ffi', 'ffl', 'ff', 'fi', 'fl']
NAMES = {'ä': 'adieresis', 'ö': 'odieresis', 'ü': 'udieresis', 'Ä': 'Adieresis', 'Ö': 'Odieresis',
         'Ü': 'Udieresis', 'ß': 'germandbls', ':': 'colon', ',': 'comma', '.': 'period'}
# letters whose sides are the same shape as another's: (letter, like, side 0=left 1=right)
LIKE = [('c', 'o', 0), ('e', 'o', 0), ('C', 'O', 0), ('G', 'O', 0), ('Q', 'O', 0), ('Q', 'O', 1),
        ('d', 'o', 0), ('q', 'o', 0), ('b', 'o', 1), ('p', 'o', 1)]
SYM = set('AHIMNOTUVWXYilovwxnmuh') | {'zero', 'eight'}
# in the italic, only letters whose two sides are alike once slanted (kerned letters, f j p and the like,
# would drag every other letter's split between its sides)
SYM_ITALIC = set('nmuoilvwxHIMNOU') | {'zero', 'eight'}

def inkbox(r, thr=0.5):
    m = r['ink'].astype(np.float32) > thr
    cols = np.nonzero(m.any(0))[0]
    return r['x'] + cols[0], r['x'] + cols[-1] + 1

def tokenizations(word, have):
    """all ways of reading a word as glyphs, ligatures optional"""
    def rest(i):
        if i == len(word): yield []; return
        for L in LIGS:
            if word.startswith(L, i) and '_'.join(L) in have:
                for t in rest(i + len(L)): yield ['_'.join(L)] + t
        for t in rest(i + 1): yield [NAMES.get(word[i], word[i])] + t
    yield from rest(0)

def solve(style, verbose=False):
    R = pickle.load(open(os.path.join(BUILD, f'raster-{style}.pkl'), 'rb'))['glyphs']
    width = {n: inkbox(r)[1] - inkbox(r)[0] for n, r in R.items()}
    eqs = []   # (left, right, gap, tracking term or None, weight)
    spaces = []   # (left, right, gap, line): gaps across a word space
    # 1. the type list's runs set solid.  The lower case (with its umlauts and ligatures, on the same line)
    # is the reference; the capitals and the umlauted capitals share a tracking term (Wagner's cards
    # letterspace their capitals).  The figures are set solid, like the lower case.
    scan, lines = DISPLAY[style]
    track_of = {0: None, 1: 0, 2: None, 3: None, 4: 0, 5: None}
    nr = 2
    for ri, run in enumerate(runs(style)):
        for a, b in zip(run, run[1:]):
            gap = inkbox(R[b])[0] - inkbox(R[a])[1]
            # An italic capital with a top that overhangs (T F P) is kerned over the lower case in the
            # display lines; next to another capital in the type list it can't be, so that pair would say
            # nothing about the side bearing it has before the lower case.
            if style == 'Italic' and ri in (1, 4) and a in 'FPT': continue
            if gap < 250: eqs.append((a, b, gap, track_of[ri], 1.0))
            elif verbose: print('  word space:', a, b, round(gap))
    # 2. display lines
    g = load(os.path.join(ROOT, 'scans', scan))
    for li, ((y0, y1), text) in enumerate(lines):
        comps, _, _ = components(g, (3650, y0, 7900, y1), minarea=100)
        gs = [bbox(G) for G in group(comps)]
        words = text.split(); best = None
        readings = [list(tokenizations(w, R)) for w in words]
        for combo in itertools.product(*readings):
            toks = [t for w in combo for t in w]
            if len(toks) != len(gs): continue
            if any(t not in width for t in toks): continue
            ratio = np.array([width[t] / (q[2] - q[0]) for t, q in zip(toks, gs)])
            err = np.std(np.log(ratio))
            if best is None or err < best[0]: best = (err, combo, np.median(ratio))
        if best is None or best[0] > 0.08:
            print(f'  {style}: cannot read "{text}" ({len(gs)} groups)'); continue
        err, combo, sc = best
        i = 0
        for k, w in enumerate(combo):
            for a, b in zip(w, w[1:]):
                eqs.append((a, b, (gs[i + 1][0] - gs[i][2]) * sc, nr + li, 1.0))
                i += 1
            if k + 1 < len(combo):
                # a word space: the same width everywhere in the line, so it ties the side bearings of the
                # words' first letters (capitals among them) to each other
                spaces.append((w[-1], combo[k + 1][0], (gs[i + 1][0] - gs[i][2]) * sc, li))
            i += 1
        if verbose: print(f'  line {li}: scale {sc:.3f} width spread {err:.3f}  {combo}')
    names = sorted(set(n for e in eqs + spaces for n in e[:2]))
    idx = {n: i for i, n in enumerate(names)}
    nl = len(lines) + nr; N = 2 * len(names) + nl + len(lines)   # tracking terms, then each line's word space
    eqs += [(a, b, gap, ('space', li), 1.0) for a, b, gap, li in spaces]
    w = np.array([e[4] for e in eqs])
    for it in range(4):
        A = []; y = []; W = []
        for (a, b, gap, li, wt), ww in zip(eqs, w):
            row = np.zeros(N); row[2 * idx[a] + 1] = 1; row[2 * idx[b]] = 1
            if isinstance(li, tuple): row[2 * len(names) + nl + li[1]] = 1
            elif li is not None: row[2 * len(names) + li] = 1
            A.append(row); y.append(gap); W.append(ww)
        sym = SYM_ITALIC if style == 'Italic' else SYM
        for n in names:
            k = 0.3 if n in sym else 0.0 if style == 'Italic' and (n in 'fjpgy' or n[0] == 'f' or n == 'germandbls') else 0.1
            row = np.zeros(N); row[2 * idx[n]] = k; row[2 * idx[n] + 1] = -k; A.append(row); y.append(0); W.append(1)
            typ = 25 if n[0].islower() else 40
            for side in (0, 1):
                row = np.zeros(N); row[2 * idx[n] + side] = 0.05; A.append(row); y.append(0.05 * typ); W.append(1)
        for a, b, side in LIKE:
            if a in idx and b in idx:
                row = np.zeros(N); row[2 * idx[a] + side] = 0.5; row[2 * idx[b] + side] = -0.5
                A.append(row); y.append(0); W.append(1)
        for j in range(nl):
            row = np.zeros(N); row[2 * len(names) + j] = 0.02; A.append(row); y.append(0); W.append(1)
        A = np.array(A); y = np.array(y); W = np.sqrt(np.array(W))
        x = np.linalg.lstsq(A * W[:, None], y * W, rcond=None)[0]
        res = (A @ x - y)[:len(eqs)]
        mad = np.median(np.abs(res)) + 1e-6
        w = np.where(np.abs(res) > max(4 * 1.48 * mad, 20), 0.0, 1.0)
    out = {n: (float(x[2 * idx[n]]), float(x[2 * idx[n] + 1])) for n in names}
    track = list(x[2 * len(names):2 * len(names) + nl])
    print(f'{style}: {len(eqs)} pairs, {int((w == 0).sum())} rejected, rms {np.sqrt(np.mean(res[w > 0] ** 2)):.1f} units;'
          f' tracking: capitals {track[0]:.0f}, display lines {[round(t) for t in track[2:]]}')
    json.dump(dict(sb=out, track=track), open(os.path.join(BUILD, f'spacing-{style}.json'), 'w'), indent=1)
    return out

if __name__ == '__main__':
    for st in [a for a in sys.argv[1:] if a in STYLES] or STYLES:
        sb = solve(st, verbose='-v' in sys.argv)
        print('  ', ' '.join(f'{n}:{l:.0f}/{r:.0f}' for n, (l, r) in sb.items() if len(n) == 1))
