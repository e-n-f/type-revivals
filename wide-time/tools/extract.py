"""Cut every letter out of the screenshots and name it from the transcription (tools/text.py).

    python3 tools/extract.py  ->  build/occ.pkl, build/check/*.png

Per page: the ink against a smoothed background; the lines' baselines (fitted straight lines through the
bottoms of the letters that stand on them); connected components, merged where their x ranges overlap (i and
its dot, the colon); the k-1 widest gaps of a line with k words split it into words. Each line's baseline is fitted again from its
named letters that stand flat on it.  A word whose groups
match its letters one to one (after the ligatures fi fl ff ffi) names them directly. Other words (touching
letters, broken hairlines) are aligned to the widths the direct matches give, by dynamic programming: a group
may hold several letters (then it's left out) or a letter may come in two pieces (then they are joined)."""
import os, sys, pickle, numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from text import PAGES, words

ROOT = os.path.join(HERE, '..'); BUILD = os.path.join(ROOT, 'build'); SCANS = os.path.join(ROOT, 'scans')
LIGS = ['ffi', 'ffl', 'fi', 'fl', 'ff']
FLAT = 'imnrhklux'


def ink_of(path):
    g = np.asarray(Image.open(path).convert('L'), np.float32)
    bg = cv2.dilate(g, np.ones((25, 25), np.uint8))          # the paper, with the ink closed over
    bg = cv2.GaussianBlur(bg, (0, 0), 15)
    dark = np.percentile(g, 0.5)
    return np.clip((bg - g) / np.maximum(bg - dark, 1), 0, 1)


def tokens(word):
    """letters, with the ligatures as one token"""
    out = []; i = 0
    while i < len(word):
        for L in LIGS:
            if word.startswith(L, i): out.append(L); i += len(L); break
        else: out.append(word[i]); i += 1
    return out


def find_lines(ink, n):
    """n baselines as (a, b): y = a + b x"""
    p = cv2.GaussianBlur((ink > 0.5).sum(1).astype(np.float32)[:, None], (0, 0), 3)[:, 0]
    # x-height bands: the n strongest separated maxima of the row profile
    order = np.argsort(-p); peaks = []
    for y in order:
        if all(abs(y - q) > 60 for q in peaks): peaks.append(int(y))
        if len(peaks) == n: break
    return sorted(peaks)


def page(pg):
    ink = ink_of(os.path.join(SCANS, f'tally-{pg}.png'))
    lines = PAGES[pg].split('\n')
    centres = find_lines(ink, len(lines))
    b = (ink > 0.5).astype(np.uint8)
    nl, lab, st, cen = cv2.connectedComponentsWithStats(b, 8)
    comps = [dict(id=i, x=st[i, 0], y=st[i, 1], w=st[i, 2], h=st[i, 3], a=st[i, 4], cy=cen[i, 1])
             for i in range(1, nl) if st[i, 4] >= 12]
    H, W = ink.shape
    res = []
    for li, (text, yc) in enumerate(zip(lines, centres)):
        cs = [c for c in comps if yc - 60 <= c['cy'] < yc + 45]
        # baseline: bottoms of the larger components near the x-height band's lower edge
        bots = np.array([(c['x'] + c['w'] / 2, c['y'] + c['h']) for c in cs if c['h'] > 25])
        med = np.median(bots[:, 1])
        sel = bots[np.abs(bots[:, 1] - med) < 6]
        bfit = np.polyfit(sel[:, 0], sel[:, 1], 1) if len(sel) > 5 else (0, med)
        base = lambda x: bfit[1] + bfit[0] * x
        # groups: x-overlap
        cs.sort(key=lambda c: c['x'])
        groups = []
        for c in cs:
            if c['a'] < 40 and c['h'] < 12 and groups:
                pass
            for G in groups[::-1][:3]:
                gx0 = min(d['x'] for d in G); gx1 = max(d['x'] + d['w'] for d in G)
                ov = min(gx1, c['x'] + c['w']) - max(gx0, c['x'])
                if ov > 0.5 * min(c['w'], gx1 - gx0): G.append(c); break
            else: groups.append([c])
        groups = [G for G in groups if sum(d['a'] for d in G) >= 30]
        groups.sort(key=lambda G: min(d['x'] for d in G))
        bx = [(min(d['x'] for d in G), max(d['x'] + d['w'] for d in G)) for G in groups]
        ws = words(text)
        # the k-1 widest gaps split the line into k words
        gaps = [bx[i + 1][0] - bx[i][1] for i in range(len(bx) - 1)]
        cut = sorted(np.argsort(gaps)[::-1][:len(ws) - 1]) if len(ws) > 1 else []
        spans = []; s = 0
        for c in cut: spans.append((s, c + 1)); s = c + 1
        spans.append((s, len(groups)))
        spacegaps = [gaps[c] for c in cut]
        for wi, ((word, flags), (g0, g1)) in enumerate(zip(ws, spans)):
            toks = tokens(word); fl = []; k = 0
            for t in toks: fl.append(flags[k]); k += len(t)
            res.append(dict(page=pg, line=li, word=wi, text=word, toks=toks, italic=fl,
                            groups=groups[g0:g1], base=bfit, lab=lab,
                            space_after=spacegaps[wi] if wi < len(spacegaps) else None))
    return ink, lab, res


def crop(ink, lab, G, base):
    ids = [d['id'] for d in G]
    x0 = min(d['x'] for d in G); x1 = max(d['x'] + d['w'] for d in G)
    y0 = min(d['y'] for d in G); y1 = max(d['y'] + d['h'] for d in G)
    P = 4; X0 = max(x0 - P, 0); Y0 = max(y0 - P, 0); X1 = x1 + P; Y1 = y1 + P
    m = np.isin(lab[Y0:Y1, X0:X1], ids).astype(np.uint8)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    sub = ink[Y0:Y1, X0:X1] * m
    yb = base[1] + base[0] * (x0 + x1) / 2
    return dict(ink=(sub * 255).astype(np.uint8), X0=X0, Y0=Y0, x0=x0, x1=x1, y0=y0, y1=y1, base=yb)


def align(toks, widths, gw):
    """DP: assign groups (widths gw) to tokens.  Returns list per token of (start, end) group range or None."""
    n, m = len(toks), len(gw)
    INF = 1e18
    D = np.full((n + 1, m + 1), INF); B = {}
    D[0, 0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i, j] >= INF: continue
            # one token over 1-2 groups
            for gj in (1, 2):
                if i < n and j + gj <= m:
                    w = sum(gw[j:j + gj]) ; e = widths.get(toks[i], 30)
                    c = D[i, j] + ((w - e) / max(e, 8)) ** 2 * 10 + (gj - 1) * 1.5
                    if c < D[i + 1, j + gj]: D[i + 1, j + gj] = c; B[(i + 1, j + gj)] = (i, j, 'one')
            # 2-3 tokens in one group (touching)
            for ti in (2, 3):
                if i + ti <= n and j < m:
                    e = sum(widths.get(t, 30) for t in toks[i:i + ti])
                    c = D[i, j] + ((gw[j] - e) / max(e, 8)) ** 2 * 10 + 1.0
                    if c < D[i + ti, j + 1]: D[i + ti, j + 1] = c; B[(i + ti, j + 1)] = (i, j, 'many')
    if D[n, m] >= INF: return None
    out = [None] * n; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, k = B[(i, j)]
        if k == 'one':
            e = widths.get(toks[pi], 30); w = sum(gw[pj:j])
            out[pi] = (pj, j) if abs(w - e) < 0.25 * e + 3 else None
        i, j = pi, pj
    return out


def main():
    allw = []; inks = {}
    for pg in PAGES:
        ink, lab, res = page(pg); inks[pg] = (ink, lab); allw += res
    # pass 1: exact counts
    wd = {}
    for w in allw:
        if len(w['toks']) == len(w['groups']):
            for t, G, it in zip(w['toks'], w['groups'], w['italic']):
                wd.setdefault((t, it), []).append(max(d['x'] + d['w'] for d in G) - min(d['x'] for d in G))
    widths = {k: float(np.median(v)) for k, v in wd.items()}
    occ = []; nwords = [0, 0, 0]
    for w in allw:
        ink, lab = inks[w['page']]
        gw = [max(d['x'] + d['w'] for d in G) - min(d['x'] for d in G) for G in w['groups']]
        if len(w['toks']) == len(w['groups']):
            asg = [(i, i + 1) for i in range(len(gw))]; nwords[0] += 1
        else:
            W = {t: widths.get((t, it), widths.get((t, False), 30)) for t, it in zip(w['toks'], w['italic'])}
            asg = align(w['toks'], W, gw); nwords[1 if asg else 2] += 1
            if asg is None: continue
        prev = None
        for k, (t, it, a) in enumerate(zip(w['toks'], w['italic'], asg)):
            if a is None: prev = None; continue
            G = sum(w['groups'][a[0]:a[1]], [])
            o = crop(ink, lab, G, w['base'])
            o.update(page=w['page'], line=w['line'], word=w['word'], pos=k, ch=t, italic=it,
                     first=(k == 0), last=(k == len(w['toks']) - 1), space_after=w['space_after'],
                     wordtext=w['text'])
            o['prev'] = prev; prev = len(occ)
            occ.append(o)
    # The baselines again, now that the letters have names: a quadratic through the bottoms of the line's
    # flat-bottomed letters (their serifs stand on the baseline), refitted without those more than 1.5 px off.
    # It follows the photographed page's curve, and isn't misled by descenders or a neighbour line's letters.
    byline = {}
    for o in occ:
        if o['ch'] in FLAT and not o['italic']: byline.setdefault((o['page'], o['line']), []).append(o)
    for k, L in byline.items():
        x = np.array([(o['x0'] + o['x1']) / 2 for o in L]); y = np.array([o['y1'] - 0.5 for o in L], float)   # y1 is the row below the ink: its edge is half a row up
        keep = np.ones(len(x), bool)
        for it in range(3):
            c = np.polyfit(x[keep], y[keep], 2 if keep.sum() >= 8 else 1)
            keep = np.abs(np.polyval(c, x) - y) < 1.5
        for o in occ:
            if (o['page'], o['line']) == k: o['base'] = float(np.polyval(c, (o['x0'] + o['x1']) / 2))
    print('words: exact', nwords[0], 'aligned', nwords[1], 'failed', nwords[2], '; letters', len(occ))
    os.makedirs(BUILD, exist_ok=True)
    pickle.dump(occ, open(os.path.join(BUILD, 'occ.pkl'), 'wb'))
    # check sheets: each page with its boxes and labels
    os.makedirs(os.path.join(BUILD, 'check'), exist_ok=True)
    for pg in PAGES:
        ink, _ = inks[pg]
        im = Image.fromarray(((1 - ink) * 255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
        for o in occ:
            if o['page'] != pg: continue
            col = (0, 0, 255) if o['italic'] else (255, 0, 0)
            d.rectangle((o['x0'], o['y0'], o['x1'], o['y1']), outline=col)
            d.text((o['x0'], o['y1'] + 2), o['ch'], fill=(0, 140, 0), font_size=16)
            d.line((o['x0'], o['base'], o['x1'], o['base']), fill=(0, 200, 0))
        im.save(os.path.join(BUILD, 'check', f'page{pg}.png'))


if __name__ == '__main__':
    main()
