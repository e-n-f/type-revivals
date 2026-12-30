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
TALL = 150                           # px: a band of ink taller than this is a line of type, not a label
# characters whose feet are flat on the baseline
FLAT = set('ABDEFHIKLMNPRTXZÆŒhiklmnrxz12457')


def em_px(size):
    return size * POINT * DPI


def gray(scan):
    return np.asarray(Image.open(os.path.join(SCANS, scan)).convert('L'), np.float32) / 255


def bands(ink):
    """the page's lines of type: (top, bottom) rows"""
    on = ink[:, LEFT:].sum(1) > 3
    out, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i > TALL: out.append((i, j))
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


def read_line(ink, a, b, size, text):
    sub = ink[a:b]
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub.astype(np.uint8), 8)
    E = em_px(size)
    speck = (0.02 * E) ** 2                                    # (a full stop is about 0.1 em across)
    keep = [i for i in range(1, n) if st[i, 4] >= speck and st[i, 0] >= LEFT]
    gs = groups_of(lab, st, keep)
    chars = [c for c in text if c != ' ']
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
        A, B = gs[k], gs[k + 1]
        gs[k:k + 2] = [dict(ids=A['ids'] + B['ids'], x0=min(A['x0'], B['x0']), x1=max(A['x1'], B['x1']))]
    # touching sorts: the widest groups, relative to their height, cut until the counts agree
    while len(gs) < len(chars):
        w = [(G['x1'] - G['x0']) / max(1, np.ptp([st[i, 1] for i in G['ids']] + [st[i, 1] + st[i, 3] for i in G['ids']]))
             for G in gs]
        k = int(np.argmax(w)); gs[k:k + 1] = split(gs[k], sub[:, :] > 0, 2)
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
        m[:, :G['x0']] = False; m[:, G['x1']:] = False
        ys, xs = np.nonzero(m)
        out.append(dict(ch=ch, size=size, word=w, x0=int(xs.min()), x1=int(xs.max()) + 1, y0=int(ys.min()) + a,
                        y1=int(ys.max()) + 1 + a, mask=m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))
    feet = [((o['x0'] + o['x1']) / 2, o['y1']) for o in out if o['ch'] in FLAT]
    if len(feet) >= 3:
        fx, fy = np.array(feet, float).T; keep = np.ones(len(fx), bool)
        for _ in range(3):
            slope, icpt = np.polyfit(fx[keep], fy[keep], 1)
            r = fy - (icpt + slope * fx); keep = np.abs(r) < max(2.0, 2.5 * np.median(np.abs(r[keep])))
    else: slope, icpt = 0.0, float(np.median([o['y1'] for o in out]))
    for o in out: o['base'] = float(icpt + slope * (o['x0'] + o['x1']) / 2)
    return out, (slope, icpt)


def read(face):
    F = S.FACES[face]
    g = gray(F['scan']); ink = g < 0.5
    bs = bands(ink)
    if len(bs) != len(F['lines']):
        raise SystemExit(f'{face}: {len(bs)} lines of type found, {len(F["lines"])} expected: {bs}')
    occ, lines = [], []
    for li, ((a, b), (size, text)) in enumerate(zip(bs, F['lines'])):
        os_, fit = read_line(ink, a, b, size, text)
        for o in os_:
            o['line'] = li
            o['gray'] = g[o['y0']:o['y1'], o['x0']:o['x1']].copy()
        occ += os_; lines.append(dict(top=a, bottom=b, size=size, text=text, fit=fit))
    return dict(occ=occ, lines=lines, scan=F['scan'])


def contact(face, data, path):
    """the page, each character's box and its reading"""
    g = gray(data['scan'])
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
