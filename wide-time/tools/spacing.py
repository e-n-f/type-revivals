"""Side bearings from the running text, by least squares.

    python3 tools/spacing.py  ->  build/spacing.pkl  {'sb': {glyph: (lsb, rsb)}, 'n': {glyph: (gaps, gaps)}, 'space': units}

Monotype set the letters of a word on their bodies with no kerning, so the gap between the inks of two
neighbours is the first's right side bearing plus the second's left one.  Between words the line's (justified)
word space comes between; a line's first letter stands its left side bearing from the page's left margin, and
its last letter its right side bearing from the right margin.  The sums leave one freedom (moving every
letter's ink right in its body): o is taken as centred.  A weak pull towards 40 units fills in what the text
never measures.  Gaps more than 3 robust deviations off the fit (indents, the short last line of a paragraph,
misread groups) are dropped and the fit repeated.  After a full stop that ends a sentence the book spaces
wider, by as much as the capitals that mostly follow it would take up in their side bearings: those gaps are
left out."""
import os, sys, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from extract import BUILD


def main():
    occ = pickle.load(open(os.path.join(BUILD, 'occ.pkl'), 'rb'))
    upp = pickle.load(open(os.path.join(BUILD, 'scale.pkl'), 'rb'))['upp']
    occ = [dict(o, i=i) for i, o in enumerate(occ)]
    gl = sorted({o['ch'] for o in occ if not o['italic']})
    var = {}
    def v(k):
        if k not in var: var[k] = len(var)
        return var[k]
    rows = []   # (dict var->coef, value, weight)
    byline = {}
    for o in occ: byline.setdefault((o['page'], o['line']), []).append(o)
    nlines = {p: max(l for (q, l) in byline if q == p) for p in {k[0] for k in byline}}
    # the margins: a line's ends more than 8 px from the page's usual ones are indented or short
    for L in byline.values(): L.sort(key=lambda o: o['x0'])
    lm = {p: np.median([L[0]['x0'] for (q, l), L in byline.items() if q == p]) for p in nlines}
    rm = {p: np.median([L[-1]['x1'] for (q, l), L in byline.items() if q == p]) for p in nlines}
    for (pg, li), L in byline.items():
        for a, b in zip(L, L[1:]):
            if a['italic'] or b['italic']: continue
            gap = (b['x0'] - a['x1']) * upp
            if a['word'] == b['word'] and b['pos'] == a['pos'] + 1:
                rows.append(({v(('r', a['ch'])): 1, v(('l', b['ch'])): 1}, gap, 1.0))
            elif b['word'] == a['word'] + 1 and a['last'] and b['first']:
                c = {v(('r', a['ch'])): 1, v(('l', b['ch'])): 1, v(('s', pg, li)): 1}
                if a['ch'] == '.' and b['ch'].isupper(): continue     # the wider space after a sentence
                rows.append((c, gap, 1.0))
        f = L[0]
        if f['word'] == 0 and f['first'] and not f['italic'] and abs(f['x0'] - lm[pg]) < 8:
            rows.append(({v(('l', f['ch'])): 1, v(('L', pg)): -1}, f['x0'] * upp, 1.0))
        e = L[-1]
        if e['last'] and not e['italic'] and abs(e['x1'] - rm[pg]) < 8:
            rows.append(({v(('r', e['ch'])): 1, v(('R', pg)): 1}, -e['x1'] * upp, 1.0))
    for g in gl:
        rows.append(({v(('l', g)): 1}, 40.0, 0.05)); rows.append(({v(('r', g)): 1}, 40.0, 0.05))
    rows.append(({v(('l', 'o')): 1, v(('r', 'o')): -1}, 0.0, 10.0))
    keep = np.ones(len(rows), bool)
    for it in range(4):
        A = np.zeros((len(rows), len(var))); y = np.zeros(len(rows)); w = np.zeros(len(rows))
        for k, (c, val, wt) in enumerate(rows):
            for j, a in c.items(): A[k, j] = a
            y[k] = val; w[k] = wt * keep[k]
        sol = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
        res = A @ sol - y
        meas = np.array([r[2] == 1.0 for r in rows])
        mad = np.median(np.abs(res[meas & keep])) * 1.4826
        keep = ~meas | (np.abs(res) < 3 * mad + 5)
        print(f'iteration {it}: {meas.sum()} gaps, {(~keep).sum()} dropped, deviation {mad:.1f} units')
    # how many kept gaps measure each side bearing: build.py trusts only those measured three times or more
    n = {}
    for (c, val, wt), k in zip(rows, keep):
        if wt != 1.0 or not k: continue
        for j in c: n[j] = n.get(j, 0) + 1
    sb = {}; cnt = {}
    for g in gl:
        sb[g] = (float(sol[var[('l', g)]]), float(sol[var[('r', g)]]))
        cnt[g] = (n.get(var[('l', g)], 0), n.get(var[('r', g)], 0))
    spaces = [sol[j] for k, j in var.items() if k[0] == 's']
    sp = float(np.percentile(spaces, 25))
    print(f'word spaces: median {np.median(spaces):.0f}, lower quartile {sp:.0f} units')
    for g in gl: print(f'  {g}: {sb[g][0]:.0f} {sb[g][1]:.0f} ({cnt[g][0]}, {cnt[g][1]})')
    pickle.dump(dict(sb=sb, n=cnt, space=sp), open(os.path.join(BUILD, 'spacing.pkl'), 'wb'))


if __name__ == '__main__':
    main()
