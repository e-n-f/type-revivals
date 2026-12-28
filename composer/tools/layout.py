"""Where a specimen's blocks are on its page, found from the rule under its heading: prints them for sources.py.

    python3 tools/layout.py page top [page top ...]

Below the heading's rule, the left column has the character set (to the next rule), then, after a rule and
the specimen's notes, the label "Solid" and its paragraph; the right column the label "1 Point Leaded", its
paragraph, "2 Point Leaded" and its paragraph. The columns' ink is cut into bands of rows at empty rows; a band
much narrower than the column is a label.
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import read

COL = 1860                  # scan pixels: a column's width
GAP = 100                   # from the left column's edge to the right's, past its width
DOWN = 1650                 # how far below the heading's rule a specimen reaches


def bands(m):
    rows = m.any(1); out, r = [], 0
    while r < len(rows):
        if rows[r]:
            s = r
            while r < len(rows) and (rows[r] or rows[r:r + 4].any()): r += 1     # gaps of under 4 rows bridged
            xs = np.nonzero(m[s:r].any(0))[0]
            out.append((s, r, xs[0], xs[-1]))
        r += 1
    return out


def blocks(page, top):
    name = read.scan if hasattr(read, 'scan') else None
    I = read.ink(f'composer-portfolio-{page:04d}.jp2')
    m = I > 0.5
    # the page's left margin: where the left column's ink starts, the first column of pixels (past the scan's
    # edge) with ink in many rows
    cols = (I > 0.5).sum(0)
    left = int(np.nonzero(cols[300:] > 400)[0][0]) + 300
    # the rule: within some rows of top, the row with the most ink across the column (it prints grey, and
    # broken in places: a lower threshold, and its sum, not its longest run)
    g = I[:, left:left + COL] > 0.12
    g = g[:-4] | g[1:-3] | g[2:-2] | g[3:-1] | g[4:]           # a thin rule, a little tilted: five rows at once
    r0 = top - 60; s = g[r0:top + 60].sum(1)
    if s.max() < 0.5 * COL: raise ValueError(f'no rule near row {top}')
    top = r0 + int(np.argmax(s)) + 2
    # (wide of the margin on the left: an italic capital starting a line leans out past it)
    L = (left - 60, left + COL); R = (left + COL + GAP - 40, left + 2 * COL + GAP)
    out = {'charset': (L[0], top + 12, L[1], top + 425)}
    # the left column below the notes' rule: the rule is a band as wide as the column, thin
    col = m[top + 450:top + DOWN, L[0]:L[1]]
    bs = bands(col)
    rule = [b for b in bs if b[1] - b[0] < 25 and b[3] - b[2] > 0.8 * COL]
    after = [b for b in bs if b[0] > rule[0][1]] if rule else bs
    paras = [b for b in after if b[3] - b[2] > 0.4 * COL]
    out['solid'] = (L[0], top + 450 + paras[0][0] - 8, L[1], top + 450 + paras[-1][1] + 8)
    col = m[top - 40:top + DOWN, R[0]:R[1]]
    bs = bands(col)
    labels = [b for b in bs if 20 < b[1] - b[0] < 55]       # (at 10 point and more, a line of type is taller)
    groups, cur = [], []
    for b in bs:
        if b in labels:
            if cur: groups.append(cur); cur = []
        else: cur.append(b)
    if cur: groups.append(cur)
    groups = [[b for b in g if b[1] - b[0] > 20] for g in groups]          # not specks of dust
    groups = [g for g in groups if sum(b[1] - b[0] for b in g) > 100][:2]
    for nm, g in zip(('1pt', '2pt'), groups):
        out[nm] = (R[0], top - 40 + g[0][0] - 8, R[1], top - 40 + g[-1][1] + 8)
    return top, left, out


if __name__ == '__main__':
    # every specimen in sources.CATALOG: tools/blocks.json
    from sources import CATALOG
    out = {}
    for code, page, top in CATALOG:
        try:
            top, left, b = blocks(page, top)
            out[code] = b
            print(code, page, top, left, {k: v[3] - v[1] for k, v in b.items()})
        except Exception as e:
            print(code, page, 'not found:', e)
    json.dump(out, open(os.path.join(HERE, 'blocks.json'), 'w'), indent=0)
