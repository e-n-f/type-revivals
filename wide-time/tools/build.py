"""Assemble Wide Time Regular from the averaged letters, filling in what the screenshots don't show from Metal Time.

    python3 tools/build.py   ->  fonts/otf/WideTime-Regular.otf, fonts/ttf/WideTime-Regular.ttf

The pages show every lowercase letter but q, and only some capitals, figures and punctuation.  The rest come
from Metal Time Regular (../metal-time), another cutting of the same design, made to match: widened by the
ratio of the two faces' shared letters' widths (lowercase, capitals and figures each their own), its heights
moved piecewise to Wide Time's descender, x-height, cap height and ascender, and its ink spread or thinned by
the shared letters' difference.  Accented letters are Wide Time's letters with Metal Time's accents, placed
as Metal Time places them."""
import os, sys, pickle, unicodedata, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'metal-time', 'tools'))
import trace
from fontio import draw, autohint
from average import X0, YT
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

ROOT = os.path.join(HERE, '..'); BUILD = os.path.join(ROOT, 'build')
MT = os.path.join(ROOT, '..', 'metal-time', 'fonts', 'otf', 'MetalTime-Regular.otf')
# Each font's version, in the head table and the name table.  Raise it with every change to the font, or font
# managers treat the new file as a duplicate of the installed one (see CONTRIBUTING.md).
VERSIONS = {'Regular': '1.000'}
FAMILY = 'Wide Time'
UPM = 1000
SPACE = 250            # the screenshots' justified word spaces: lower quartile 205, median 277
# A side bearing measured from n gaps is weighed n : 1 against Metal Time's (widened): the text measures the
# lowercase hundreds of times, most capitals once or twice.
# The book sets a thin space before the semicolon, as English printers did: its gaps don't measure the sort
METAL_SPACING = {'semicolon'}
OWN = {'fi': 'f_i', 'ff': 'f_f', ',': 'comma', '.': 'period', '-': 'hyphen', ';': 'semicolon',
       '(': 'parenleft', ')': 'parenright', '’': 'quoteright'}
FIGS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
for i, f in enumerate(FIGS): OWN[str(i)] = f
KERNED = ('f', 'j', 'f_f', 'f_i', 'f_l', 'f_f_i', 'f_f_l')


class Img:
    """ink raster placed in glyph space: column 0 at x = x0, row 0 at y = top (y up), 1 unit per px"""
    def __init__(self, ink, x0, top):
        self.ink = np.asarray(ink, np.float32); self.x0 = float(x0); self.top = float(top)
    def rows_y(self): return self.top - np.arange(self.ink.shape[0])
    def cols_x(self): return self.x0 + np.arange(self.ink.shape[1])
    def bbox(self, thr=0.5):
        m = self.ink > thr
        ys = np.nonzero(m.any(1))[0]; xs = np.nonzero(m.any(0))[0]
        return self.x0 + xs[0], self.top - ys[-1], self.x0 + xs[-1] + 1, self.top - ys[0]
    def select(self, keep):
        X, Y = np.meshgrid(self.cols_x(), self.rows_y())
        return Img(np.where(keep(X, Y), self.ink, 0), self.x0, self.top)
    def components(self, thr=0.35):
        m = (self.ink > thr).astype(np.uint8)
        n, lab = cv2.connectedComponents(m, connectivity=8)
        return [Img(np.where(cv2.dilate((lab == i).astype(np.uint8), np.ones((5, 5))) > 0, self.ink, 0),
                    self.x0, self.top) for i in range(1, n)]
    def shift(self, dx, dy): return Img(self.ink, self.x0 + dx, self.top + dy)
    def union(self, o):
        x0 = min(self.x0, o.x0); top = max(self.top, o.top)
        x1 = max(self.x0 + self.ink.shape[1], o.x0 + o.ink.shape[1])
        bot = min(self.top - self.ink.shape[0], o.top - o.ink.shape[0])
        W = int(np.ceil(x1 - x0)) + 1; H = int(np.ceil(top - bot)) + 1
        out = np.zeros((H, W), np.float32)
        for im in (self, o):
            M = np.float32([[1, 0, im.x0 - x0], [0, 1, top - im.top]])
            out = np.maximum(out, cv2.warpAffine(im.ink, M, (W, H), flags=cv2.INTER_LINEAR))
        return Img(out, x0, top)
    def rot180(self):
        H, W = self.ink.shape
        b = self.bbox(); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        return Img(self.ink[::-1, ::-1].copy(), 2 * cx - (self.x0 + W - 1), 2 * cy - (self.top - H + 1))
    def anchor(self, lo, hi):
        s = self.select(lambda X, Y: (Y >= lo) & (Y <= hi))
        w = s.ink.sum(0)
        if w.sum() == 0: b = self.bbox(); return (b[0] + b[2]) / 2
        return float((w * self.cols_x()).sum() / w.sum())
    def thin(self, d):
        """move the outline inwards by d units (signed distance field)"""
        if abs(d) < 0.3: return self
        P = 8
        m = np.pad(self.ink, P) > 0.5
        din = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
        dout = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
        sdf = cv2.GaussianBlur(din - dout, (0, 0), 1.0)
        return Img(np.clip(0.5 + (sdf - d), 0, 1), self.x0 - P, self.top + P)
    def clean(self, frac=0.03):
        """drop specks: components smaller than frac of the largest"""
        m = (self.ink > 0.5).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        if n <= 2: return self
        big = st[1:, 4].max()
        keep = np.zeros_like(m)
        for i in range(1, n):
            if st[i, 4] >= frac * big: keep |= (lab == i).astype(np.uint8)
        keep = cv2.dilate(keep, np.ones((7, 7), np.uint8))
        return Img(self.ink * keep, self.x0, self.top)


def spread(a, b):
    """how far b's outline lies outside a's on average: the difference of their ink areas over a's perimeter"""
    m = (a.ink > 0.5).astype(np.uint8)
    per = sum(cv2.arcLength(c, True) for c in cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0])
    return ((b.ink > 0.5).sum() - m.sum()) / per


# --- Metal Time's glyphs as rasters
def flatten(rec):
    polys = []; cur = []
    for op, args in rec.value:
        if op == 'moveTo': cur = [args[0]]
        elif op == 'lineTo': cur.append(args[0])
        elif op == 'curveTo':
            p0 = np.array(cur[-1]); p1, p2, p3 = [np.array(a) for a in args]
            for t in np.linspace(0, 1, 17)[1:]:
                cur.append(tuple((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3))
        elif op == 'qCurveTo':
            raise ValueError('quadratic')
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: polys.append(np.array(cur))
            cur = []
    return polys


def rasterize(font, name, S=4):
    gs = font.getGlyphSet(); rec = RecordingPen(); gs[name].draw(rec)
    polys = flatten(rec)
    if not polys: return None
    allp = np.vstack(polys)
    x0 = np.floor(allp[:, 0].min()) - 4; top = np.ceil(allp[:, 1].max()) + 4
    W = int(np.ceil(allp[:, 0].max() - x0)) + 5; H = int(np.ceil(top - allp[:, 1].min())) + 5
    acc = np.zeros((H * S, W * S), np.int32)
    for P in polys:
        area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
        m = np.zeros_like(acc, np.uint8)
        pts = np.c_[(P[:, 0] - x0) * S, (top - P[:, 1]) * S].round().astype(np.int32)
        cv2.fillPoly(m, [pts], 1)
        acc += m.astype(np.int32) * (1 if area > 0 else -1)
    ink = (acc != 0).astype(np.float32)
    ink = cv2.resize(ink, (W, H), interpolation=cv2.INTER_AREA)
    return Img(ink, x0, top)


def remap(im, kx, ymap):
    """x scaled by kx about the origin; heights moved by ymap (Metal Time's height -> Wide Time's)"""
    b = im.bbox(0.01)
    nx0 = np.floor(b[0] * kx) - 6; nx1 = np.ceil(b[2] * kx) + 6
    ntop = np.ceil(ymap(b[3])) + 6; nbot = np.floor(ymap(b[1])) - 6
    W = int(nx1 - nx0); H = int(ntop - nbot)
    X = nx0 + np.arange(W); Y = ntop - np.arange(H)
    # invert ymap numerically
    ys = np.linspace(b[1] - 50, b[3] + 50, 4000); my = ymap(ys)
    srcy = np.interp(Y, my, ys)
    mx = np.tile(((X / kx) - im.x0)[None, :], (H, 1)).astype(np.float32)
    myy = np.tile((im.top - srcy)[:, None], (1, W)).astype(np.float32)
    out = cv2.remap(im.ink, mx, myy, cv2.INTER_LINEAR, borderValue=0)
    return Img(out, nx0, ntop)


def heights(G, top_of, bottom_of):
    t = lambda cs: float(np.median([G[c].bbox()[3] for c in cs if c in G]))
    b = lambda cs: float(np.median([G[c].bbox()[1] for c in cs if c in G]))
    return dict(desc=b('p'), xh=t('xvwz'), cap=t('THIEBDR'), asc=t('bdhkl'))


def klass(n):
    base = n.split('.')[0]
    if base in FIGS: return 'fig'
    if base[:1].isupper(): return 'uc'
    return 'lc'


def build():
    avg = pickle.load(open(os.path.join(BUILD, 'avg.pkl'), 'rb'))
    SP = pickle.load(open(os.path.join(BUILD, 'spacing.pkl'), 'rb'))
    G = {}; ownsb = {}
    for ch, a in avg.items():
        n = OWN.get(ch, ch)
        G[n] = Img(a['ink'], X0, YT).clean()
        ownsb[n] = (SP['sb'][ch], SP['n'][ch])
    mt = TTFont(MT)
    mtcmap = {v: k for k, v in mt.getBestCmap().items()}
    names = [n for n in mt.getGlyphOrder() if n not in ('.notdef', 'space', 'nbspace') and '.' not in n]
    M = {n: rasterize(mt, n) for n in names}
    M = {n: v for n, v in M.items() if v is not None}
    hm = mt['hmtx']
    mtsb = {}
    for n in M:
        bp = BoundsPen(mt.getGlyphSet()); mt.getGlyphSet()[n].draw(bp)
        mtsb[n] = (bp.bounds[0], hm[n][0] - bp.bounds[2])

    # Metal Time -> Wide Time
    hw = heights(G, None, None); hm_ = heights(M, None, None)
    print('Wide Time heights', {k: round(v) for k, v in hw.items()}, 'Metal Time', {k: round(v) for k, v in hm_.items()})
    kn = ['desc', 'xh', 'cap', 'asc'] if hm_['asc'] > hm_['cap'] else ['desc', 'xh', 'cap']
    src = np.array([-2000, 0] + [hm_[k] for k in kn] + [3000], float)
    dst = np.array([-2000, 0] + [hw[k] for k in kn] + [3000], float)
    o = np.argsort(src); src, dst = src[o], dst[o]
    ymap = lambda y: np.interp(y, src, dst)
    width = lambda im: im.bbox()[2] - im.bbox()[0]
    kx = {}
    for k in ('lc', 'uc', 'fig'):
        shared = [n for n in G if n in M and klass(n) == k and (len(n) == 1 or n in FIGS)]
        kx[k] = float(np.median([width(G[n]) / width(M[n]) for n in shared]))
        print(f'{k}: Wide Time {kx[k]:.3f} times as wide, from {" ".join(shared)}')
    T = {n: remap(im, kx[klass(n)], ymap) for n, im in M.items()}
    d = {}
    for k in ('lc', 'uc', 'fig'):
        shared = [n for n in G if n in T and klass(n) == k]
        d[k] = float(np.median([spread(G[n], T[n]) for n in shared]))
        print(f'{k}: Metal Time\'s ink lies {d[k]:.1f} units outside Wide Time\'s -> thinned so much')
    T = {n: im.thin(d[klass(n)]) for n, im in T.items()}

    # the glyphs: Wide Time's own where it has them, Metal Time's otherwise
    out = {}; sbs = {}; origin = {}
    for n in M:
        if n in G: out[n] = G[n]; origin[n] = 'wide'
        else: out[n] = T[n]; origin[n] = 'metal'
    out['dotlessi'] = [c for c in G['i'].components() if c.bbox()[1] < hw['xh'] * 0.5][0]; origin['dotlessi'] = 'wide'
    out['quoteleft'] = G['quoteright'].rot180()
    out['quoteleft'] = out['quoteleft'].shift(0, G['quoteright'].bbox()[1] - out['quoteleft'].bbox()[1])
    origin['quoteleft'] = 'wide'
    # accented letters: the letter's own, the accent Metal Time's, placed relative to the letter as there
    for n in M:
        u = mtcmap.get(n)
        if u is None: continue
        dec = unicodedata.decomposition(chr(u)).split()
        if len(dec) != 2 or dec[0].startswith('<'): continue
        base = mt.getBestCmap().get(int(dec[0], 16))
        if base is None: continue
        if base == 'i': base = 'dotlessi'
        if origin.get(base) != 'wide': continue
        below = dec[1] == '0327'
        h = hw['cap'] if base[0].isupper() else hw['xh']
        acc = T[n]; mb = T[base] if base in T else T['i']
        if below:
            mark = acc.select(lambda X, Y: Y < -6); ab = lambda im: im.anchor(0, 0.3 * h)
        else:
            cs = acc.components()
            mark = [c for c in cs if c.bbox()[1] >= h * 0.75]
            if not mark: print('  no accent found in', n); continue
            m = mark[0]
            for c in mark[1:]: m = m.union(c)
            mark = m; ab = lambda im: im.anchor(0.7 * h, h)
        off = mark.anchor(-1e9, 1e9) - ab(mb)
        b = out[base]
        out[n] = b.union(mark.shift(ab(b) + off - mark.anchor(-1e9, 1e9), 0))
        origin[n] = 'composed'; sbs[n] = base

    def sb(n):
        base = n
        if n in sbs: base = sbs[n]
        if base == 'dotlessi': base = 'i'
        if n.startswith('f_'):
            last = n.split('_')[-1]
            return sb('f')[0], sb(last)[1]
        ml, mr = mtsb.get(base, mtsb.get(n))
        k = kx[klass(base)]
        ml, mr = ml * k, mr * k
        if base in ownsb and base not in METAL_SPACING:
            (l, r), (nl, nr) = ownsb[base]
            return (nl * l + ml) / (nl + 1), (nr * r + mr) / (nr + 1)
        if n == 'quoteleft':
            (l, r), (nl, nr) = ownsb['quoteright']
            return (nr * r + ml) / (nr + 1), (nl * l + mr) / (nl + 1)
        return ml, mr

    glyphs = {}; adv = {}
    for n, im in out.items():
        segs = trace.trace(im.ink)
        outl = [[(s[0],) + tuple((p[0] + im.x0, p[1] + im.top) for p in s[1:]) for s in c] for c in segs]
        bp = BoundsPen(None); draw(bp, outl)
        xmin, _, xmax, _ = bp.bounds
        l, r = sb(n)
        if n not in KERNED: l, r = max(l, 3), max(r, 3)
        glyphs[n] = [[(s[0],) + tuple((p[0] - xmin + l, p[1]) for p in s[1:]) for s in c] for c in outl]
        adv[n] = int(round(xmax - xmin + l + r))
    # tabular figures: on the widest figure's body, centred
    fw = max(adv[f] for f in FIGS)
    for f in FIGS:
        dx = (fw - adv[f]) / 2
        glyphs[f + '.tf'] = [[(s[0],) + tuple((p[0] + dx, p[1]) for p in s[1:]) for s in c] for c in glyphs[f]]
        adv[f + '.tf'] = fw
    glyphs['space'] = glyphs['nbspace'] = []; adv['space'] = adv['nbspace'] = SPACE
    glyphs['.notdef'] = [[('L', (50, 0), (50, 700)), ('L', (50, 700), (450, 700)), ('L', (450, 700), (450, 0)), ('L', (450, 0), (50, 0))]]
    adv['.notdef'] = 500
    print('from the screenshots:', ' '.join(sorted(n for n in origin if origin[n] == 'wide')))
    print('from Metal Time:', ' '.join(sorted(n for n in origin if origin[n] == 'metal')))
    return glyphs, adv, hw, mt


FEA = """
languagesystem DFLT dflt;
languagesystem latn dflt;
feature liga {{ {liga} }} liga;
feature tnum {{ {tnum} }} tnum;
feature pnum {{ {pnum} }} pnum;
"""


def font(otf, built):
    glyphs, adv, hw, mt = built
    style = 'Regular'
    order = ['.notdef', 'space', 'nbspace'] + sorted((n for n in glyphs if n not in ('.notdef', 'space', 'nbspace')),
                                                     key=lambda n: ('.' in n or '_' in n, n))
    have = set(order)
    liga = ' '.join(f'sub {" ".join(p)} by {"_".join(p)};' for p in (['f', 'f', 'i'], ['f', 'f', 'l'], ['f', 'f'], ['f', 'i'], ['f', 'l'])
                    if '_'.join(p) in have)
    fea = FEA.format(liga=liga, tnum=' '.join(f'sub {f} by {f}.tf;' for f in FIGS),
                     pnum=' '.join(f'sub {f}.tf by {f};' for f in FIGS))
    psname = FAMILY.replace(' ', '') + '-' + style
    VERSION = VERSIONS[style]
    fb = FontBuilder(UPM, isTTF=not otf)
    fb.setupGlyphOrder(order)
    cmap = {u: n for u, n in mt.getBestCmap().items() if n in have}
    fb.setupCharacterMap(cmap)
    if otf:
        cs = {}
        for n in order:
            pen = T2CharStringPen(adv[n], None); draw(ReverseContourPen(pen), glyphs[n]); cs[n] = pen.getCharString()
        fb.setupCFF(psname, {'FullName': f'{FAMILY} {style}', 'FamilyName': FAMILY, 'Weight': style}, cs, {})
    else:
        gl = {}
        for n in order:
            pen = TTGlyphPen(None); draw(pen, glyphs[n], quad=True); gl[n] = pen.glyph()
        fb.setupGlyf(gl)
    lsb = {}
    for n in order:
        bp = BoundsPen(None); draw(bp, glyphs[n], quad=not otf)
        lsb[n] = int(np.floor(bp.bounds[0])) if bp.bounds else 0
    fb.setupHorizontalMetrics({n: (adv[n], lsb[n]) for n in order})
    asc, desc = 800, -250
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=200)
    fb.setupNameTable({
        'familyName': FAMILY, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': f'{FAMILY} {style}',
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': 'Traced from photographs of the wide version of Times New Roman as printed in Stanley Morison\'s A Tally of Types; the letters it does not show are Metal Time\'s, widened to match.',
        'description': 'A revival of the wide version of Monotype\'s Times New Roman, averaged from the running text of A Tally of Types.',
    })
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=200, usWinAscent=1000, usWinDescent=330,
                sxHeight=int(round(hw['xh'])), sCapHeight=int(round(hw['cap'])), usWeightClass=400,
                achVendID='NONE', fsType=0, fsSelection=0x40)
    fb.setupPost(italicAngle=0)
    fb.font['head'].fontRevision = float(VERSION)
    addOpenTypeFeaturesFromString(fb.font, fea)
    d = os.path.join(ROOT, 'fonts', 'otf' if otf else 'ttf')
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f'{psname}.{"otf" if otf else "ttf"}')
    fb.save(p)
    if not otf: autohint(p)
    print('wrote', os.path.relpath(p, ROOT), len(order), 'glyphs')


if __name__ == '__main__':
    b = build()
    font(True, b); font(False, b)
