"""Read the scans: every character of every source line, in its cell of the typewriter's fixed grid.

A typewriter moves the same distance for every character, so a line's characters sit in cells of one width
(the pitch), from a starting phase.  The reader finds a block's lines, fits the pitch (shared by the block's
lines) and each line's phase, puts every piece of ink in its cell, and lines the cells up with the text:
the occupied cells fall into runs (words), matched to the text's words by their lengths.

    python3 tools/read.py [Face ...]          # build/occ-<Face>.pkl
    python3 tools/read.py contact [Face ...]  # also build/contact-<Face>.png: every character read, labelled
"""
import sys, os, pickle, numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sources as S

ROOT = os.path.join(HERE, '..')
SCANS = os.path.join(ROOT, 'scans'); BUILD = os.path.join(ROOT, 'build')
Image.MAX_IMAGE_PIXELS = None
# characters that sit on the baseline, for finding it
BASE = set('abcdefhiklmnorstuvwxzABCDEFGHIKLMNOPRSTUVWXYZ123456789äöüßÄÖÜ!?&')
SKIP = S.X

_cache = {}
def gray(name):
    if name not in _cache:
        _cache[name] = np.asarray(Image.open(os.path.join(SCANS, name)).convert('L'), np.float32) / 255
    return _cache[name]

def block_gray(scan, box, factor=1.0, blur=0.0):
    """a block of a scan, (x0, x1, y0, y1) in the scan's pixels; resampled by factor (bicubic), for a scan much
    coarser than the 600 dpi the reader is tuned for; blurred first (blur: in the scan's pixels) for one printed
    as a halftone, whose strokes are dots"""
    x0, x1, y0, y1 = box; g = gray(scan)[y0:y1, x0:x1]
    if blur: g = cv2.GaussianBlur(g, (0, 0), blur)
    if factor == 1.0: return g
    # (a finer scan, such as the guide's 1200 dpi, averaged down)
    return cv2.resize(g, (int(round(g.shape[1] * factor)), int(round(g.shape[0] * factor))),
                      interpolation=cv2.INTER_CUBIC if factor > 1 else cv2.INTER_AREA)

def ink_of(region):
    """ink 0..1: paper (its median) -> 0, the darkest ink -> 1"""
    bg = np.median(region); dark = np.percentile(region, 0.2)
    return np.clip((bg - region) / max(bg - dark, 0.2) * 1.1, 0, 1)

def components(ink):
    m = (ink > 0.5).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 6: continue
        if w > 300 and h < 20: continue                    # a rule
        if ink[lab == i].max() < 0.55: continue            # a grey footnote mark
        out.append(dict(id=i, x=int(x), y=int(y), w=int(w), h=int(h), a=int(a), cx=float(cen[i][0]),
                        cy=float(cen[i][1])))
    return out, lab

def lines_of(comps, tall_at=0.75, H=None, join=0.6):
    """the block's lines: the tall components clustered by their feet; then every other one given to a line.
    (tall_at: what counts as tall, as a fraction of the median height: lower for a block with a line of lower
    case without ascenders; H, the height of a tall character, where most of a block's are short signs)"""
    big = [c for c in comps if c['a'] > 40]
    H = H or float(np.median([c['h'] for c in big]))
    tall = sorted([c for c in big if c['h'] > tall_at * H], key=lambda c: c['y'] + c['h'])
    groups = []
    for c in tall:
        f = c['y'] + c['h']
        if groups and f - groups[-1]['foot'] < join * H:
            groups[-1]['c'].append(c); groups[-1]['foot'] = float(np.median([d['y'] + d['h'] for d in groups[-1]['c']]))
        else: groups.append(dict(c=[c], foot=f))
    groups = [g for g in groups if len(g['c']) >= 3]
    # a small group of raised marks (" ' * on a darker print) a little above a line's feet is part of that line
    merged = []
    for g in sorted(groups, key=lambda g: -len(g['c'])):
        near = [m for m in merged if abs(m['foot'] - g['foot']) < 1.0 * H]
        if near and len(g['c']) < 0.5 * len(near[0]['c']): near[0]['c'] += g['c']
        else: merged.append(g)
    groups = sorted(merged, key=lambda g: g['foot'])
    lines = []
    for g in groups:
        base = float(np.median([c['y'] + c['h'] for c in g['c'] if c['h'] > 0.75 * H]))
        top = float(np.percentile([c['y'] for c in g['c']], 10))
        lines.append(dict(base=base, top=top, comps=[]))
    ids = {id(c) for g in groups for c in g['c']}
    for g, L in zip(groups, lines): L['comps'] = list(g['c'])
    for c in comps:
        if id(c) in ids: continue
        # inside a line: within its height (a flat bar, such as an = bar, well inside it; an underscore just
        # above the next line's capitals belongs to the line above)
        flat = c['h'] < 0.3 * H and c['w'] > 0.5 * H
        if flat:
            # a crossbar or arm broken off its letter (T, E, F in a light print): over the top of a tall piece
            # of a line, overlapping it
            on = [L for L in lines for t in L['comps'] if t['h'] > 0.75 * H and
                  min(t['x'] + t['w'], c['x'] + c['w']) - max(t['x'], c['x']) > 0 and abs(c['cy'] - t['y']) < 0.35 * H]
            if on: on[0]['comps'].append(c); continue
        inside = [L for L in lines if L['top'] + (0.25 if flat else -0.15) * H <= c['cy'] <= L['base']]
        if inside: inside[0]['comps'].append(c); continue
        def cost(L):
            # an underscore: wide and flat, below its line's baseline by up to about a cap height
            if flat and L['base'] < c['cy'] < L['base'] + 1.1 * H: return -1.0
            if c['cy'] > L['base']: return (c['cy'] - L['base']) / H          # comma: below
            return 1.5 * max(0.0, L['top'] - c['cy']) / H                     # an accent: above
        best = min(lines, key=cost)
        if cost(best) < 0.9: best['comps'].append(c)
    return lines, H

def fit_pitch(lines, nominal):
    """the pitch that puts the most characters' centres on a lattice, in every line at once"""
    def score(p):
        s = 0.0
        for L in lines:
            xs = np.array([c['cx'] for c in L['comps'] if c['a'] > 40])
            z = np.exp(2j * np.pi * xs / p); s += abs(z.sum())
        return s
    ps = np.arange(0.85 * nominal, 1.15 * nominal, 0.05)
    p = max(ps, key=score)
    fine = np.arange(p - 0.1, p + 0.1, 0.005)
    return float(max(fine, key=score))

def phase(L, p):
    xs = np.array([c['cx'] for c in L['comps'] if c['a'] > 40])
    z = np.exp(2j * np.pi * xs / p).mean()
    return float(np.angle(z) / (2 * np.pi) * p)        # a cell's centre is at phase + k p

def sloped_parts(c, ks, c0, p, lab, base, slant):
    """a piece of ink spanning cells ks (touching letters of a sloped face) cut into the cells' parts, along the
    slope (at height h above the baseline, h * slant further right).  A sloped script's letters overlap their
    cells' edges, so a cut leaves a letter with a scrap of its neighbour (the tip of Roma's A's leg in the B's
    cell): a part's small pieces (under a third of its largest), each touching the next cell's part, go to it"""
    box = lab[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']] == c['id']
    ys = np.arange(c['y'], c['y'] + c['h'])[:, None]; xs = np.arange(c['x'], c['x'] + c['w'])[None, :]
    sx = xs - (base - ys) * slant
    parts = {k: box & (sx >= c0 + (k - 0.5) * p) & (sx < c0 + (k + 0.5) * p) for k in ks}
    # (the ends: what lies beyond the first and last cells along the slope)
    parts[ks[0]] |= box & (sx < c0 + (ks[0] - 0.5) * p); parts[ks[-1]] |= box & (sx >= c0 + (ks[-1] + 0.5) * p)
    moves = []
    for k in ks:
        n, lb, st, _ = cv2.connectedComponentsWithStats(parts[k].astype(np.uint8), 8)
        if n <= 2: continue
        big = st[1:, 4].max()
        for i in range(1, n):
            if st[i, 4] >= big / 3: continue
            piece = lb == i
            near = cv2.dilate(piece.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            for j in (k - 1, k + 1):
                if j in parts and (near & parts[j]).any(): moves.append((k, j, piece)); break
    for k, j, piece in moves:
        parts[k] &= ~piece; parts[j] |= piece
    return parts


def cells(L, p, lab, ink, slant=0.0):
    """{cell number: ink of that cell (in line-block coordinates)}: each component in the cell of its centre;
    one spanning more than a cell (touching characters) is cut at the cells' edges: upright, or for a sloped
    face (slant, the tangent of its slope), along the slope from the baseline, where its letters' sides are"""
    c0 = phase(L, p); out = {}
    # the line's own pitch and phase, fitted to its characters' centres: the block's pitch is a little off for
    # some lines, and over fifty cells a fifth of a pixel adds up to ten
    pts = [(round((c['cx'] - c0) / p), c['cx']) for c in L['comps'] if c['a'] > 40 and c['w'] < 1.2 * p]
    if len(pts) >= 8:
        ks, xs = np.array(pts, float).T; keep = np.ones(len(ks), bool)
        for _ in range(3):
            p1, c1 = np.polyfit(ks[keep], xs[keep], 1)
            r = xs - (c1 + p1 * ks); keep = np.abs(r) < max(3.0, 2.5 * np.median(np.abs(r[keep])))
        if abs(p1 - p) < 0.02 * p: p, c0 = float(p1), float(c1)
    # The words' own phases: the paragraphs are justified with half spaces (a half-step key), and
    # every character after one sits half a cell off the line's cells.  The line's characters fall into words
    # (centres more than 1.3 cells apart); a word whose characters sit, on the whole, more than a quarter of a
    # cell off is read on its own cells, numbered on from the word before with a blank cell between
    big = sorted([c for c in L['comps'] if c['a'] > 40 and c['w'] < 1.2 * p], key=lambda c: c['cx'])
    segs = []
    for c in big:
        if segs and c['cx'] - segs[-1][-1]['cx'] < 1.3 * p: segs[-1].append(c)
        else: segs.append([c])
    shifts = []
    for sg in segs:
        z = np.exp(2j * np.pi * (np.array([c['cx'] for c in sg]) - c0) / p).mean()
        off = float(np.angle(z) / (2 * np.pi) * p)
        shifts.append((sg[0]['x'] - 0.75 * p, sg[-1]['x'] + sg[-1]['w'] + 0.75 * p, off if abs(off) > 0.25 * p else 0.0))
    def shift_of(c):
        if not shifts: return 0.0
        inside = [sh for sh in shifts if sh[0] <= c['cx'] <= sh[1]]
        if inside: return inside[0][2]
        return min(shifts, key=lambda sh: min(abs(c['cx'] - sh[0]), abs(c['cx'] - sh[1])))[2]
    # each segment's cells numbered on from the last: bump[i], added to its cell numbers
    bump = []; last = None; b = 0
    for sg, sh in zip(segs, shifts):
        ks = [int(round((c['cx'] - c0 - sh[2]) / p)) for c in sg]
        if last is not None and min(ks) + b <= last + 1: b = last + 2 - min(ks)
        bump.append(b); last = max(ks) + b
    def place_of(c):
        """(the shift of c's word, its cells' numbering bump)"""
        if not shifts: return 0.0, 0
        inside = [i for i, sh in enumerate(shifts) if sh[0] <= c['cx'] <= sh[1]]
        i = inside[0] if inside else min(range(len(shifts)), key=lambda i: min(abs(c['cx'] - shifts[i][0]), abs(c['cx'] - shifts[i][1])))
        return shifts[i][2], bump[i]
    centre = {}
    # and what's left of it, cell by cell: the median offset of the characters in the six cells to either side.
    # A straight line isn't always enough: in some specimens an alphabet drifts by a sixth of a cell from its
    # a to its z and the figures after it start afresh (a page not quite flat on the copier)
    res = {}
    for c in L['comps']:
        if c['a'] > 40 and c['w'] < 1.2 * p:
            sh, b = place_of(c)
            k = round((c['cx'] - c0 - sh) / p); res.setdefault(k + b, []).append(c['cx'] - (c0 + sh + k * p))
    rk = {k: float(np.mean(v)) for k, v in res.items()}
    def drift(k):
        near = [r for j, r in rk.items() if abs(j - k) <= 6]
        return float(np.median(near)) if len(near) >= 5 else 0.0
    typical = float(np.median([c['a'] for c in L['comps'] if c['a'] > 40]))
    for c in L['comps']:
        if c['a'] < 0.04 * typical: continue       # a speck of the page (a period is a tenth of a letter)
        sh, b = place_of(c); cs0 = c0 + sh
        ks = [int(round((c['cx'] - cs0) / p))]
        if c['w'] > 1.35 * p:
            ks = list(range(int(round((c['x'] - cs0) / p)), int(round((c['x'] + c['w'] - cs0) / p)) + 1))
        if slant and len(ks) > 1:
            # (the cells it covers by more than a third of a cell: not the cell before, where a run of touching
            # capitals starts a hair over its edge, Roma's BC giving the A a sliver of its B)
            ks = list(range(int(round((c['x'] - cs0) / p + 0.33)), int(round((c['x'] + c['w'] - cs0) / p - 0.33)) + 1))
            parts = sloped_parts(c, ks, cs0, p, lab, L['base'], slant)
        for k in ks:
            lo = cs0 + (k - 0.5) * p; hi = cs0 + (k + 0.5) * p
            x0 = c['x'] if len(ks) == 1 else max(c['x'], int(np.floor(lo)))
            x1 = c['x'] + c['w'] if len(ks) == 1 else min(c['x'] + c['w'], int(np.ceil(hi)))
            if x1 <= x0: continue
            m = np.zeros_like(lab, dtype=bool)
            if slant and len(ks) > 1:
                m[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']] = parts[k]
                if not m.any(): continue
            else:
                m[c['y']:c['y'] + c['h'], x0:x1] = lab[c['y']:c['y'] + c['h'], x0:x1] == c['id']
            # a slice of a wide piece is a character of that cell only if it has a fair share of ink: not the
            # tail of a script letter's stroke reaching into the space beside it
            if len(ks) > 1 and m.sum() < 0.3 * typical:
                if out.get(k + b) is None: continue
            out.setdefault(k + b, []).append(m); centre[k + b] = cs0 + k * p
    return out, centre, p, drift

def trim_neighbours(m, base, H, gap):
    """a character's ink without a neighbouring line's character that touches it (Bookface's ¼, whose
    numerator touches the g of the line above).  Only where the ink reaches further than any character does
    above its baseline (1.8 cap heights; a stacked fraction's numerator reaches 1.4) or below it (0.9): it is
    cut where the neighbour's descender ends, a quarter of a cap height below the upper line's baseline (gap:
    the distance between the lines' baselines)"""
    ys = np.nonzero(m.any(1))[0]
    if not len(ys): return m
    m = m.copy()
    if ys[0] < base - 1.8 * H: m[:max(0, int(round(base - gap + 0.27 * H)))] = False
    if ys[-1] > base + 0.9 * H: m[int(round(base + 0.27 * H)):] = False
    return m

def runs_of(ks):
    ks = sorted(ks); out = []
    for k in ks:
        if out and k == out[-1][-1] + 1: out[-1].append(k)
        else: out.append([k])
    return out

def align(words, runs, weight=None, offsets=None):
    """words to runs: a word takes one run of its length, or a few runs one cell apart whose cells add up to its
    length (a sign typed with a space beside it); words or runs left over are skipped.  (weight: each run's ink,
    0 to 1 of a typical character's: a speck of the page, skipped, costs half what a letter does, so that a line
    of single letters with a speck at its end doesn't drop its first letter instead and read every other one a
    cell late.  offsets: each word's place in its text, in characters: of two readings that skip as much, the
    one whose words keep their distances from each other in the text wins (a keyboard line whose ´ didn't print:
    its ; and " keep their own cells, rather than each taking its left neighbour's))"""
    n, m = len(words), len(runs)
    weight = weight or [1.0] * m
    # (the states: words and runs used, and the last matched word's place relative to its run's, its anchor)
    best = {(0, 0, None): (0.0, None)}; at = {(0, 0): [None]}
    def relax(key, cost, back):
        if key not in best:
            at.setdefault(key[:2], []).append(key[2])
        elif cost >= best[key][0] - 1e-12: return
        best[key] = (cost, back)
    for i in range(n + 1):
        for j in range(m + 1):
            for a in at.get((i, j), []):
                key = (i, j, a); c = best[key][0]
                if i < n: relax((i + 1, j, a), c + 1, ('skipw', key))
                if j < m: relax((i, j + 1, a), c + 0.5 + 0.5 * weight[j], ('skipr', key))
                if i < n:
                    tot = 0
                    for t in range(j, m):
                        if t > j and runs[t][0] - runs[t - 1][-1] != 2: break
                        tot += len(runs[t])
                        if tot == len(words[i]):
                            cc = c + 0.5 * (t - j); an = None
                            if offsets is not None:
                                an = runs[j][0] - offsets[i]
                                if a is not None: cc += 0.02 * min(abs(an - a), 25)
                            relax((i + 1, t + 1, an), cc, ('match', key, i, j, t))
                        if tot >= len(words[i]): break
    ends = [k for k in best if k[0] == n and k[1] == m]
    key = min(ends, key=lambda k: best[k][0]); cost = best[key][0]
    out = []
    while best[key][1] is not None:
        b = best[key][1]
        if b[0] == 'match':
            _, prev, wi, j0, t = b; slots = [k for r in runs[j0:t + 1] for k in r]
            out += list(zip(words[wi], slots))
        key = b[1]
    return out, cost


def on_line(chs, feet, H, where=''):
    """the feet (x, y) of the characters chs that a baseline goes through: where a line's 3 4 5 7 9 stand well below
    its 1 2 0, as old-style figures do, theirs are left out (a line of figures has no letters to outvote them)"""
    foot = {}
    for ch, f in zip(chs, feet): foot.setdefault(ch, []).append(f[1])
    lo = [v for c in '34579' for v in foot.get(c, [])]; on = [v for c in '120' for v in foot.get(c, [])]
    if lo and on and np.median(lo) - np.median(on) > 0.15 * H:
        print(f'   {where}: old-style figures, their feet off the line', file=sys.stderr)
        return [f for ch, f in zip(chs, feet) if ch not in '34579']
    return feet

CUTS = os.path.join(ROOT, 'cuts')
CUT_SCALE = 4


def hand_cut(face, ch, li, x, base, H, pl, gray8, shape):
    """a character cut out by hand, where it is fused with its neighbours (Roma's capitals: the B's bowl and
    the C's back one stroke): cuts/<Face>-line<li>-U+<code>.png, the scan around the character's cell, 4 times
    enlarged, with the neighbours' ink painted out in white.  The character is what is left dark.  (opts: cuts,
    the face's name; cut, its characters cut so, from its capitals' line.)  A cell without one has its template
    written to build/cuts/ (the same picture, untouched), and is read as usual"""
    if not face: return None
    x0, x1 = int(round(x - 1.25 * pl)), int(round(x + 1.25 * pl))
    y0, y1 = int(round(base - 1.6 * H)), int(round(base + 0.7 * H))
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(shape[1], x1), min(shape[0], y1)
    name = f'{face}-line{li}-U+{ord(ch):04X}.png'
    path = os.path.join(CUTS, name)
    if not os.path.exists(path):
        os.makedirs(os.path.join(BUILD, 'cuts'), exist_ok=True)
        g = gray8[y0:y1, x0:x1]
        g = g if g.dtype == np.uint8 else (np.clip(g, 0, 1) * 255).astype(np.uint8)
        big = cv2.resize(g, ((x1 - x0) * CUT_SCALE, (y1 - y0) * CUT_SCALE), interpolation=cv2.INTER_NEAREST)
        cv2.imwrite(os.path.join(BUILD, 'cuts', name), big)
        return None
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is not None and im.ndim == 3:          # (colour, and what's painted out may be transparent: on white)
        a = im[..., 3:4] / 255.0 if im.shape[2] == 4 else 1.0
        im = cv2.cvtColor(np.uint8(im[..., :3] * a + 255 * (1 - a)), cv2.COLOR_BGR2GRAY)
    if im is None or im.shape != ((y1 - y0) * CUT_SCALE, (x1 - x0) * CUT_SCALE):
        raise SystemExit(f'{path}: not the template\'s size ({(x1 - x0) * CUT_SCALE} x {(y1 - y0) * CUT_SCALE})')
    small = cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    m = np.zeros(shape, bool)
    # (kept: what is still as dark as the scan's ink there; what was painted out is white)
    m[y0:y1, x0:x1] = small < 200
    return m


def read_block(scan, box, pitch, texts, opts={}):
    """opts: ref, which lines are reference prints for their characters ('last2', the default: the alphabet
    lines; 'all'; 'none'); hi, False for a print too coarse to use where the character has finer ones; scale,
    for a resampled block whose type is not at its pitch's size (typed at another pitch than its element's):
    its cells made this much wider than the pitch's, its characters the size of the others'; above, characters
    whose ink below the baseline is a neighbour's; struck, characters with a separate mark above them that is
    the line above's underscore; despeck, characters (seen once) whose small separate specks
    are the scan's; one, characters of one mark whose cell also holds another line's (a hyphen under the line
    above's underscore); slant, the tangent of a sloped face's slope, along which touching letters are cut"""
    x0, x1, y0, y1 = box
    factor = S.RESAMPLE.get(scan)
    if factor:
        # resampled to 600 dpi: first by the scan's nominal factor, then again by the pitch found there, so that
        # every block's cells come out at 60 or 50 px, as the 600-dpi scans' do
        target = 600 / pitch * opts.get('scale', 1.0)
        for _ in range(3):
            g8 = block_gray(scan, box, factor, opts.get('blur', 0.0)); ink = ink_of(g8)
            comps, lab = components(ink); lines, H = lines_of(comps, opts.get('tall', 0.75), opts.get('H'), opts.get('join', 0.6))
            if len(lines) != len(texts): break
            p = fit_pitch(lines, target)
            if abs(p - target) < 0.05: break
            factor *= target / p
    else:
        factor = 1.0
        g8 = block_gray(scan, box); ink = ink_of(g8); comps, lab = components(ink); lines, H = lines_of(comps, opts.get('tall', 0.75), opts.get('H'), opts.get('join', 0.6))
    if len(lines) != len(texts):
        raise SystemExit(f'{scan} {box}: found {len(lines)} lines, expected {len(texts)}')
    dpi = 600 * opts.get('scale', 1.0) if S.RESAMPLE.get(scan) else gray(scan).shape[1] / 8.5
    p = fit_pitch(lines, dpi / pitch)
    ref = opts.get('ref', 'last2')
    occ = []; report = []
    # the distance from one baseline to the next in the paragraph (its first lines, single spaced), for the
    # face's line spacing
    lead = float(np.median(np.diff([M['base'] for M in lines[:4]])))
    for li, (L, text) in enumerate(zip(lines, texts)):
        cs, centre, pl, drift = cells(L, p, lab, ink, opts.get("slant", 0.0))
        runs = runs_of(cs)
        amount = {k: float(np.any(v, axis=0).sum()) for k, v in cs.items()}
        typical = float(np.median(list(amount.values()))) if amount else 1.0
        import re
        offs = [mt.start() for mt in re.finditer(r'\S+', text)]
        wts = [min(1.0, sum(amount[k] for k in r) / len(r) / typical) for r in runs]
        pairs, cost = align(text.split(), runs, wts, offs)
        # an underscore typed in a line of signs sits so low that it goes with the line below (where a single-
        # spaced line's capitals nearly reach it): the line read without it, if that matches more
        if '_' in text and len(pairs) < 0.8 * sum(len(w) for w in text.split()):
            t2 = text.replace('_', ' ')
            p2, c2 = align(t2.split(), runs, wts, [mt.start() for mt in re.finditer(r'\S+', t2)])
            if len(p2) > len(pairs): pairs, cost = p2, c2; text = t2
        # the baseline: a straight line through the feet of the characters that sit on it (the scans are a
        # little skewed, so one height for the whole line would be off by several pixels at its ends)
        feet = []
        for ch, k in pairs:
            if ch in BASE:
                m = np.any(cs[k], axis=0); ys, xs = np.nonzero(m)
                feet.append((centre[k], ys.max() + 1))
        feet = on_line([q[0] for q in pairs if q[0] in BASE], feet, H, f'{scan} line {li}')
        a, b = L['base'], 0.0
        # (a line with fewer than four: level, through their median; a line mostly of descenders, as in a
        # print of an element, has its tall characters' feet well below the baseline)
        if 2 <= len(feet) < 4: a = float(np.median([f[1] for f in feet]))
        if len(feet) >= 4:
            fx, fy = np.array(feet, float).T; keep = np.ones(len(fx), bool)
            for _ in range(3):
                b, a = np.polyfit(fx[keep], fy[keep], 1)
                r = fy - (a + b * fx); keep = np.abs(r) < max(3.0, 2.5 * np.median(np.abs(r[keep])))
        base_at = lambda x: a + b * x
        gap = float(np.median(np.diff([M['base'] for M in lines])))       # from one baseline to the next
        report.append((text, len(pairs), sum(len(w) for w in text.split()), cost))
        first = min((k for _, k in pairs), default=None)     # the line's first character's cell
        for ch, k in pairs:
            if ch == SKIP: continue
            m = trim_neighbours(np.any(cs[k], axis=0), base_at(centre[k]), H, gap)
            if ch in opts.get('above', ''):     # a mark that never reaches below the baseline: what does is a neighbour's
                m[int(round(base_at(centre[k]))):] = False
            if ch in opts.get('struck', ''):    # a separate mark wholly above the capitals: the line above's underscore
                n, lab1, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
                for i in range(1, n):
                    if st[i, 1] + st[i, 3] < base_at(centre[k]) - 1.05 * H:
                        # (kept as that underscore, where the line above lost its own to this line: the guide's)
                        if opts.get("lowbar") and st[i, 2] > 0.5 * p:
                            bar = lab1 == i; ys, xs = np.nonzero(bar)
                            Y0, Y1 = max(0, ys.min() - 4), min(ink.shape[0], ys.max() + 5)
                            X0, X1 = max(0, xs.min() - 4), min(ink.shape[1], xs.max() + 5)
                            occ.append(dict(ch='_', ink=np.where(bar[Y0:Y1, X0:X1], ink[Y0:Y1, X0:X1], 0).astype(np.float32),
                                            ref=ref == 'all', hi=opts.get('hi', True), factor=factor, X0=X0, Y0=Y0,
                                            x0=centre[k] + drift(k), base=float(base_at(centre[k]) - gap),
                                            w=int(xs.max() - xs.min() + 1), top=int(ys.min()), bottom=int(ys.max() + 1),
                                            line=(scan, box, li - 1), cell=k, first=False, scan=scan, off=(x0, y0)))
                        m[lab1 == i] = False
            if ch in opts.get('one', ''):       # one mark only: the piece nearest half the x-height (a hyphen
                # with the line above's underscore over it)
                n, lab1, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
                if n > 2:
                    mid = base_at(centre[k]) - 0.35 * H
                    keep = 1 + int(np.argmin([abs(cen[i][1] - mid) for i in range(1, n)]))
                    m = lab1 == keep
            if ch in opts.get('despeck', ''):   # a speck of the scan beside a character seen once: dropped
                n, lab1, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
                if n > 2:
                    big = st[1:, 4].max()
                    for i in range(1, n):
                        if st[i, 4] < 0.15 * big: m[lab1 == i] = False
            cut = hand_cut(opts.get('cuts') if ch in opts.get('cut', '') and li == 1 else None, ch, li, centre[k], base_at(centre[k]), H, pl, g8, m.shape)
            if cut is not None: m = cut
            else:
                # with the faint ink around the strokes (a light print's edges, below the threshold), within the cell
                lo, hi = int(np.floor(centre[k] - 0.6 * pl)), int(np.ceil(centre[k] + 0.6 * pl))
                grown = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
                cols = np.arange(m.shape[1]); grown[:, (cols < lo) | (cols >= hi)] = False
                m = m | grown
            if not m.any(): print(f'   {scan} line {li}: no ink left for {ch} in cell {k}'); continue
            ys, xs = np.nonzero(m)
            Y0, Y1 = max(0, ys.min() - 4), min(ink.shape[0], ys.max() + 5)
            X0, X1 = max(0, xs.min() - 4), min(ink.shape[1], xs.max() + 5)
            crop = np.where(m[Y0:Y1, X0:X1], ink[Y0:Y1, X0:X1], 0).astype(np.float32)
            occ.append(dict(ch=ch, ink=crop, ref=ref == 'all' or (ref == 'last2' and li >= len(texts) - 2),
                            hi=opts.get('hi', True), factor=factor, X0=X0, Y0=Y0, x0=centre[k] + drift(k),
                            base=float(base_at(centre[k])), w=int(xs.max() - xs.min() + 1),
                            top=int(ys.min()), bottom=int(ys.max() + 1), line=(scan, box, li), cell=k, first=k == first,
                            scan=scan, off=(x0, y0)))
    return occ, p, report, lead

def cased(face, occ):
    """a face whose lower-case keys type small capitals: each letter a capital or a small capital by its height,
    whichever of its two alphabets' prints it is nearer (the pages' words of capitals and of small capitals are
    hard to tell apart by eye)"""
    texts = {(scan, box): t for scan, box, pitch, t, *_ in S.FACES[face]}
    text = lambda o: texts[o['line'][:2]][o['line'][2]]
    h = lambda o: o['bottom'] - o['top']
    moved = 0
    for U in S.UC:
        up = [h(o) for o in occ if o['ch'] == U and text(o) == S.UC]
        lo = [h(o) for o in occ if o['ch'] == U.lower() and text(o) == S.LC]
        if not up or not lo or np.median(up) - np.median(lo) < 2: continue
        mid = (np.median(up) + np.median(lo)) / 2
        for o in occ:
            if o['ch'] in (U, U.lower()) and text(o) not in (S.UC, S.LC):
                ch = U if h(o) > mid else U.lower()
                if ch != o['ch']: o['ch'] = ch; moved += 1
    print(f'   {face}: {moved} letters read as the other case, by their heights')

def read(face):
    occ = []; pitches = []; leads = []
    for scan, box, pitch, texts, *opts in S.FACES[face]:
        o, p, report, lead = read_block(scan, box, pitch, texts, *opts)
        occ += o; pitches.append((p, pitch)); leads.append(lead)
        for text, got, want, cost in report:
            if got < want: print(f'   {face}: {got}/{want} in "{text[:50]}"')
    if face in getattr(S, 'SMALL_CAPS', ()): cased(face, occ)
    return occ, pitches, leads

def contact(face, occ, out):
    cell = 70; cols = 30; rows = (len(occ) + cols - 1) // cols
    sheet = Image.new('L', (cols * cell, rows * cell), 255); d = ImageDraw.Draw(sheet)
    for i, o in enumerate(sorted(occ, key=lambda o: o['ch'])):
        im = Image.fromarray(((1 - o['ink']) * 255).astype(np.uint8)); im.thumbnail((cell - 8, cell - 20))
        x, y = (i % cols) * cell, (i // cols) * cell
        sheet.paste(im, (x + 4, y + 18)); d.text((x + 3, y + 1), o['ch'], fill=0, font_size=15)
    sheet.save(out)

if __name__ == '__main__':
    os.makedirs(BUILD, exist_ok=True)
    for face in [a for a in sys.argv[1:] if a in S.FACES] or S.FACES:
        occ, pitches, leads = read(face)
        n = len(set(o['ch'] for o in occ))
        print(f'{face}: {len(occ)} characters, {n} different; pitch ' +
              ', '.join(f'{p:.2f} px (1/{nominal} inch)' for p, nominal in pitches) +
              f'; {pitches[0][1] * pitches[0][0] / leads[0]:.2f} lines to the inch')
        pickle.dump(dict(occ=occ, pitches=pitches, leads=leads), open(os.path.join(BUILD, f'occ-{face}.pkl'), 'wb'))
        if 'contact' in sys.argv: contact(face, occ, os.path.join(BUILD, f'contact-{face}.png'))
