"""Assemble the traced glyphs into fonts.

    python3 tools/build.py [Regular|Italic|Bold ...]   ->  fonts/otf/*.otf, fonts/ttf/*.ttf
"""
import sys, os, json, pickle, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'common'))
import trace, vec
from extract import CAP
from sheets import PATCHES, SHEETS, ALTERNATES
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen, ControlBoundsPen
from fontTools.cu2qu import curve_to_quadratic
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

ROOT = os.path.join(os.path.dirname(__file__), '..')
BUILD = os.path.join(ROOT, 'build')
# Each font's version, in the head table and the name table.  Raise a font's version with every change to
# that font, or font managers treat the new file as a duplicate of the installed one (see CONTRIBUTING.md).
VERSIONS = {'Regular': '1.000', 'Italic': '1.000', 'Bold': '1.000'}
FAMILY = 'Metal Time'
UPM = 1000
FIGW = 500                       # tabular figures (tnum) on an en (Halbgeviert) body, as Bauer cast 6-12 p
SPACE = 250

UNI = {
    'space': 0x20, 'exclam': 0x21, 'quotedbl': 0x22, 'ampersand': 0x26, 'quotesingle': 0x27,
    'parenleft': 0x28, 'parenright': 0x29, 'asterisk': 0x2A, 'comma': 0x2C, 'hyphen': 0x2D,
    'period': 0x2E, 'slash': 0x2F, 'colon': 0x3A, 'semicolon': 0x3B, 'equal': 0x3D, 'question': 0x3F,
    'bracketleft': 0x5B, 'bracketright': 0x5D, 'section': 0xA7, 'guillemotleft': 0xAB,
    'paragraph': 0xB6, 'periodcentered': 0xB7, 'guillemotright': 0xBB, 'emdash': 0x2014,
    'endash': 0x2013, 'quoteleft': 0x2018, 'quoteright': 0x2019, 'quotesinglbase': 0x201A,
    'quotedblleft': 0x201C, 'quotedblright': 0x201D, 'quotedblbase': 0x201E, 'dagger': 0x2020,
    'dotlessi': 0x131, 'germandbls': 0xDF, 'ae': 0xE6, 'oe': 0x153,
    'AE': 0xC6, 'OE': 0x152, 'nbspace': 0xA0, 'guilsinglleft': 0x2039, 'guilsinglright': 0x203A,
}
for c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ': UNI[c] = ord(c)
FIGS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
for i, f in enumerate(FIGS): UNI[f] = 0x30 + i
ACCENTED = {  # name: (base, mark name, unicode)
    'aacute': ('a', 'acute', 0xE1), 'agrave': ('a', 'grave', 0xE0), 'acircumflex': ('a', 'circumflex', 0xE2),
    'eacute': ('e', 'acute', 0xE9), 'egrave': ('e', 'grave', 0xE8), 'ecircumflex': ('e', 'circumflex', 0xEA),
    'edieresis': ('e', 'dieresis', 0xEB), 'iacute': ('dotlessi', 'acute', 0xED), 'igrave': ('dotlessi', 'grave', 0xEC),
    'icircumflex': ('dotlessi', 'circumflex', 0xEE), 'idieresis': ('dotlessi', 'dieresis', 0xEF),
    'oacute': ('o', 'acute', 0xF3), 'ograve': ('o', 'grave', 0xF2), 'ocircumflex': ('o', 'circumflex', 0xF4),
    'uacute': ('u', 'acute', 0xFA), 'ugrave': ('u', 'grave', 0xF9), 'ucircumflex': ('u', 'circumflex', 0xFB),
    'yacute': ('y', 'acute', 0xFD), 'ydieresis': ('y', 'dieresis', 0xFF), 'ccedilla': ('c', 'cedilla', 0xE7),
    'Aacute': ('A', 'acute.cap', 0xC1), 'Agrave': ('A', 'grave.cap', 0xC0), 'Acircumflex': ('A', 'circumflex.cap', 0xC2),
    'Eacute': ('E', 'acute.cap', 0xC9), 'Egrave': ('E', 'grave.cap', 0xC8), 'Ecircumflex': ('E', 'circumflex.cap', 0xCA),
    'Edieresis': ('E', 'dieresis.cap', 0xCB), 'Iacute': ('I', 'acute.cap', 0xCD), 'Igrave': ('I', 'grave.cap', 0xCC),
    'Icircumflex': ('I', 'circumflex.cap', 0xCE), 'Idieresis': ('I', 'dieresis.cap', 0xCF),
    'Oacute': ('O', 'acute.cap', 0xD3), 'Ograve': ('O', 'grave.cap', 0xD2), 'Ocircumflex': ('O', 'circumflex.cap', 0xD4),
    'Uacute': ('U', 'acute.cap', 0xDA), 'Ugrave': ('U', 'grave.cap', 0xD9), 'Ucircumflex': ('U', 'circumflex.cap', 0xDB),
    'Yacute': ('Y', 'acute.cap', 0xDD), 'Ydieresis': ('Y', 'dieresis.cap', 0x178), 'Ccedilla': ('C', 'cedilla', 0xC7),
}
NATIVE_BASE = {'adieresis': 'a', 'odieresis': 'o', 'udieresis': 'u', 'Adieresis': 'A', 'Odieresis': 'O',
               'Udieresis': 'U'}
NATIVE_ACC = {'adieresis': 0xE4, 'odieresis': 0xF6, 'udieresis': 0xFC,
              'Adieresis': 0xC4, 'Odieresis': 0xD6, 'Udieresis': 0xDC}
KERNED = ('f', 'j', 'f_f', 'f_i', 'f_l', 'f_f_i', 'f_f_l', 'germandbls')   # sorts that may overhang their body

class Img:
    """ink raster placed in glyph space: column 0 at x = x0, row 0 at y = top (y up)"""
    def __init__(self, ink, x0, top):
        self.ink = np.asarray(ink, np.float32); self.x0 = float(x0); self.top = float(top)
    @classmethod
    def of(cls, r): return cls(r['ink'], r['x'], r['top'])
    def rows_y(self): return self.top - np.arange(self.ink.shape[0])
    def cols_x(self): return self.x0 + np.arange(self.ink.shape[1])
    def bbox(self, thr=0.5):
        m = self.ink > thr
        ys = np.nonzero(m.any(1))[0]; xs = np.nonzero(m.any(0))[0]
        return self.x0 + xs[0], self.top - ys[-1], self.x0 + xs[-1] + 1, self.top - ys[0]
    def select(self, keep):
        """keep(xgrid, ygrid) -> bool array"""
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
            # sub-pixel placement by affine warp
            M = np.float32([[1, 0, im.x0 - x0], [0, 1, top - im.top]])
            out = np.maximum(out, cv2.warpAffine(im.ink, M, (W, H), flags=cv2.INTER_LINEAR))
        return Img(out, x0, top)
    def rot180(self):
        """turned about the centre of its ink"""
        H, W = self.ink.shape
        b = self.bbox(); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        return Img(self.ink[::-1, ::-1].copy(), 2 * cx - (self.x0 + W - 1), 2 * cy - (self.top - H + 1))
    def anchor(self, lo, hi):
        """horizontal centre of the ink between heights lo and hi"""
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
        sdf = din - dout                      # >0 inside
        sdf = cv2.GaussianBlur(sdf, (0, 0), 1.0)
        ink = np.clip(0.5 + (sdf - d), 0, 1)
        return Img(ink, self.x0 - P, self.top + P)

def stroke(im):
    """typical stroke thickness: twice the median of the distance transform's ridge"""
    m = (im.ink > 0.5).astype(np.uint8)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    ridge = (d >= cv2.dilate(d, np.ones((3, 3)))) & (d > 2)
    return 2 * np.median(d[ridge])

def stem(im, lo, hi):
    """median width of the ink runs across rows lo..hi (font units above the baseline): a stem's weight"""
    s = im.select(lambda X, Y: (Y >= lo) & (Y <= hi)).ink > 0.5
    runs = []
    for row in s:
        if not row.any(): continue
        d = np.diff(np.r_[0, row.astype(np.int8), 0])
        runs += list(np.nonzero(d == -1)[0] - np.nonzero(d == 1)[0])
    return float(np.median(runs))

def spread(a, b):
    """how far b's outline lies outside a's on average: the difference of their ink areas over a's perimeter"""
    m = (a.ink > 0.5).astype(np.uint8)
    per = cv2.arcLength(max(cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0], key=len), True)
    per = sum(cv2.arcLength(c, True) for c in cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0])
    return ((b.ink > 0.5).sum() - m.sum()) / per

def patch(target, source, centre, r):
    """Replace the ink of `target` within r of `centre` (raster pixels) by `source`'s, after
    shifting `source` to match `target` best around the damage (r to 3r).  Returns the new ink."""
    m = np.asarray(target, np.float32); n = np.asarray(source, np.float32)
    H, W = m.shape; cx, cy = centre
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - cx, yy - cy)
    wgt = ((d > r) & (d < 3 * r)).astype(np.float32)
    shifted = lambda dx, dy: cv2.warpAffine(n, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H),
                                            flags=cv2.INTER_LINEAR)
    err = lambda dx, dy: float((wgt * (shifted(dx, dy) - m) ** 2).sum())
    best = min((err(dx, dy), dx, dy) for dy in range(-40, 41, 2) for dx in range(-n.shape[1], W, 2))
    for step in (1, 0.25):   # refine
        _, bx, by = best
        best = min([best] + [(err(bx + i * step, by + j * step), bx + i * step, by + j * step)
                             for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)])
    alpha = np.clip((1.4 * r - d) / (0.4 * r), 0, 1)     # inside r, fading out to 1.4r
    return alpha * shifted(best[1], best[2]) + (1 - alpha) * m

def build(style):
    data = pickle.load(open(os.path.join(BUILD, f'raster-{style}.pkl'), 'rb'))
    R = data['glyphs']; meta = data['meta']
    sp = json.load(open(os.path.join(BUILD, f'spacing-{style}.json')))['sb']
    italic = style == 'Italic'
    XH = meta['xheight']
    G = {n: Img.of(r) for n, r in R.items()}
    for n, (src, centre, r) in PATCHES.get(style, {}).items():
        G[n] = Img(patch(G[n].ink, G[src].ink, centre, r), G[n].x0, G[n].top)
        print(f'  patched {n} from {src}')
    st_main = np.median([stem(G[c], 0.25 * XH, 0.6 * XH) for c in 'iu'])

    # the characters from the Bauer card, and its letters that are drawn differently (stylistic set 1).
    # Its print is a little heavier or lighter than Wagner's: thinned or thickened to Wagner's weight.
    bg = pickle.load(open(os.path.join(BUILD, f'raster-BG-{style}.pkl'), 'rb'))['glyphs']
    B = {n: Img.of(r) for n, r in bg.items()}
    d = np.median([spread(G[c], B[c + '.bg']) for c in 'abcdehiklmnoqrstuvwxz'])
    print(f'{style}: the Bauer card\'s ink lies {d:.1f} units outside Wagner\'s -> thinned {d:.1f}')
    for n, im in B.items():
        if n.endswith('.bg'):
            if n[:-3] in ALTERNATES[style]: G[n[:-3] + '.ss01'] = im.thin(d)
        else: G[n] = im.thin(d)

    # the accent line is a smaller size, which is drawn heavier: thin it to the stroke of the main size
    st_small = np.median([stem(G['acc.' + c], 0.25 * XH, 0.6 * XH) for c in ('iacute', 'igrave', 'uacute', 'ugrave')])
    thin = (st_small - st_main) / 2
    print(f'{style}: x-height {XH:.0f}, stroke {st_main:.1f}; accent line stroke {st_small:.1f} -> thinned {thin:.1f}')
    for n in list(G):
        if n.startswith('acc.'): G[n] = G[n].thin(thin)

    # --- marks
    marks = {}
    def body_and_marks(im, h):
        cs = im.components()
        body = [c for c in cs if c.bbox()[1] < h * 0.6]
        mk = [c for c in cs if c.bbox()[1] >= h * 0.6]
        return body, mk
    def merge(ims):
        out = ims[0]
        for o in ims[1:]: out = out.union(o)
        return out
    for src, mname, h in [('acc.aacute', 'acute', XH), ('acc.agrave', 'grave', XH), ('acc.acircumflex', 'circumflex', XH),
                          ('acc.Eacute', 'acute.cap', CAP), ('acc.Egrave', 'grave.cap', CAP),
                          ('acc.Ecircumflex', 'circumflex.cap', CAP), ('adieresis', 'dieresis', XH),
                          ('Adieresis', 'dieresis.cap', CAP)]:
        body, mk = body_and_marks(G[src], h)
        if not mk:   # the mark touches its letter (the italic È): cut above the letter's height
            mk = [G[src].select(lambda X, Y: Y > h + 12)]; body = [G[src].select(lambda X, Y: Y <= h + 12)]
            print(f'  {src}: mark cut off above {h + 12:.0f}')
        b = merge(body); m = merge(mk)
        marks[mname] = (m, m.anchor(-1e9, 1e9) - b.anchor(0.7 * h, h))
    for src, mname, h in [('acc.ccedilla', 'cedilla', XH)]:
        im = G[src]
        m = im.select(lambda X, Y: Y < -6)
        b = im.select(lambda X, Y: Y >= 0)
        marks[mname] = (m, m.anchor(-1e9, 1e9) - b.anchor(0, 0.3 * h))

    # --- derived glyphs
    i_ = G['i']
    body = [c for c in i_.components() if c.bbox()[1] < XH * 0.5]
    G['dotlessi'] = merge(body)
    for name, (base, mk, u) in ACCENTED.items():
        if base not in G: continue
        h = CAP if base[0].isupper() else XH
        m, off = marks[mk]
        b = G[base]
        if mk == 'cedilla':
            ax = b.anchor(-1e9, 0.3 * h)
            m = m.shift(0, b.bbox()[1] - 0)
        else:
            ax = b.anchor(0.7 * h, h)
        cx = m.anchor(-1e9, 1e9)
        dy = 0
        if base[0].isupper() and mk.endswith('.cap'):
            dy = max(0, b.bbox()[3] + 25 - m.bbox()[1])      # keep clear of a tall base
        G[name] = b.union(m.shift(ax + off - cx, dy))
    for n in ('ae', 'oe', 'AE', 'OE'):
        G[n] = G['acc.' + n]
    # ) and ]: ( and [ turned; Times's opening quotes are its closing ones turned
    G['parenright'] = G['parenleft'].rot180(); G['bracketright'] = G['bracketleft'].rot180()
    G['quoteleft'] = G['quoteright'].rot180(); G['quotedblleft'] = G['quotedblright'].rot180()
    for a, b in (('parenright', 'parenleft'), ('bracketright', 'bracketleft'), ('quoteleft', 'quoteright'),
                 ('quotedblleft', 'quotedblright')):    # at the height of what they turn
        G[a] = G[a].shift(0, G[b].bbox()[1] - G[a].bbox()[1])
    G['quotesingle'] = G['quoteright']; G['quotedbl'] = G['quotedblright']
    qb = G['quotedblbase'].bbox(); qr = G['quoteright'].bbox()
    G['quotesinglbase'] = G['quoteright'].shift(0, qb[1] - qr[1])
    # en dash: the em dash with its middle taken out
    em = G['emdash']; b = em.bbox(); L = b[2] - b[0]; cut = L * 0.5
    left = em.select(lambda X, Y: X < b[0] + (L - cut) / 2)
    right = em.select(lambda X, Y: X >= b[2] - (L - cut) / 2)
    G['endash'] = left.union(right.shift(-cut, 0))
    # single guillemets: one chevron of the double ones
    # », as Wagner's « turned (Bauer's are smaller); turned rather than mirrored, so the italic's keep their slant
    G['guillemotright'] = G['guillemotleft'].rot180()
    for d_, s_ in (('guillemotleft', 'guilsinglleft'), ('guillemotright', 'guilsinglright')):
        cs = sorted(G[d_].components(), key=lambda c: c.bbox()[0])
        G[s_] = cs[0] if d_ == 'guillemotright' else cs[-1]
    for f in FIGS: G[f + '.tf'] = G[f]

    # --- side bearings
    def sb(n):
        base = n.split('.')[0]
        alt = '.ss01' if n.endswith('.ss01') else ''
        if base.startswith('f_') or (base == 'germandbls' and n not in sp):
            # The type lists set the ligatures and ß apart, so nothing measures them against the letters.
            # A ligature has the left side of its f and the right side of its last letter; ß the left of
            # the f (it is the long s and s) and the right of the b.
            last = base.split('_')[-1] if base != 'germandbls' else 'b'
            last = last + alt if last == 'f' else last
            l, r = sb('f' + alt)[0], sb(last)[1]
            return l, r
        for k in (n, base, ACCENTED.get(n, (None,))[0], NATIVE_BASE.get(n), 'i' if n == 'dotlessi' else None,
                  'parenleft' if n == 'parenright' else None, 'bracketleft' if n == 'bracketright' else None):
            if k in sp:
                l, r = sp[k]
                if n in ('parenright', 'bracketright'): l, r = r, l
                break
        else:
            l = r = 0.06 * (G[n].bbox()[3] - G[n].bbox()[1]) + 15  # punctuation and the rest
            if italic and n in ('parenleft', 'parenright', 'bracketleft', 'bracketright'):
                l = r = 10                  # slanted: their boxes overhang the next letter's
            if n in ('period', 'comma', 'colon', 'semicolon', 'quoteright', 'quotesingle', 'quoteleft',
                     'quotedblleft', 'quotedblright', 'quotedblbase', 'quotesinglbase', 'quotedbl', 'exclam',
                     'periodcentered'):
                l = r = 0.5 * st_main
        if n.endswith('.ss01') and base in sp:
            # a Bauer alternate takes Wagner's letter's spacing, measured from the same place: the side
            # bearings are kept where the two letters' inks would line up
            wl, wr = sp[base]
            wb, ab = G[base].bbox(), G[n].bbox()
            off = (wb[0] + wb[2]) / 2 - (ab[0] + ab[2]) / 2
            l = wl + (ab[0] + off - wb[0]); r = wr + (wb[2] - ab[2] - off)
        if not italic and n not in KERNED and base not in KERNED:
            l, r = max(l, 5), max(r, 5)
        return l, r

    names = [n for n in G if not n.startswith('acc.')]
    order = ['.notdef', 'space', 'nbspace'] + sorted(names, key=lambda n: (n not in UNI, n))
    glyphs = {}; adv = {}
    for n in names:
        segs = trace.trace(G[n].ink)
        im = G[n]
        outl = [[(s[0],) + tuple((p[0] + im.x0, p[1] + im.top) for p in s[1:]) for s in c] for c in segs]
        bp = BoundsPen(None); draw(bp, outl)
        xmin, _, xmax, _ = bp.bounds
        cb = ControlBoundsPen(None); draw(cb, outl)
        if max(bp.bounds[0] - cb.bounds[0], cb.bounds[2] - bp.bounds[2]) > 40:
            print(f'  note: {n} has long curve handles')
        l, r = sb(n)
        if n.endswith('.tf'):
            w = max(FIGW, xmax - xmin + 30); l = (w - (xmax - xmin)) / 2; r = w - (xmax - xmin) - l
        glyphs[n] = [[(s[0],) + tuple((p[0] - xmin + l, p[1]) for p in s[1:]) for s in c] for c in outl]
        adv[n] = int(round(xmax - xmin + l + r))
    glyphs['space'] = glyphs['nbspace'] = []; adv['space'] = adv['nbspace'] = SPACE
    glyphs['.notdef'] = [[('L', (50, 0), (50, 700)), ('L', (50, 700), (450, 700)), ('L', (450, 700), (450, 0)), ('L', (450, 0), (50, 0))]]
    adv['.notdef'] = 500
    order = list(dict.fromkeys(order))
    return order, glyphs, adv, XH

def draw(pen, contours, quad=False):
    R = lambda p: (round(p[0], 1 if not quad else 0), round(p[1], 1 if not quad else 0))
    for c in contours:
        pen.moveTo(R(c[0][1]))
        for s in c:
            if s[0] == 'L': pen.lineTo(R(s[2]))
            elif quad:
                q = curve_to_quadratic([tuple(p) for p in s[1:]], 0.5)
                pen.qCurveTo(*[R(p) for p in q[1:]])
            else: pen.curveTo(*[R(p) for p in s[2:]])
        pen.closePath()

FEA = """
languagesystem DFLT dflt;
languagesystem latn dflt;
feature liga {{ {liga} }} liga;
feature tnum {{ {tnum} }} tnum;
feature pnum {{ {pnum} }} pnum;
{extra}
"""

def font(style, otf=True):
    order, glyphs, adv, XH = build(style)
    have = set(order)
    lig = lambda parts: f'sub {" ".join(parts)} by {"_".join(parts)};'
    liga = ' '.join(lig(p) for p in (['f', 'f', 'i'], ['f', 'f', 'l'], ['f', 'f'], ['f', 'i'], ['f', 'l'])
                    if '_'.join(p) in have)
    tnum = ' '.join(f'sub {f} by {f}.tf;' for f in FIGS)
    pnum = ' '.join(f'sub {f}.tf by {f};' for f in FIGS)
    extra = ''
    alt = [n for n in order if n.endswith('.ss01')]
    if alt:
        subs = ' '.join(f'sub {n[:-5]} by {n};' for n in alt)
        # Bauer had no ffi or ffl: with its f, they are its ff and an i or l
        for l in 'il':
            if f'f_f_{l}' in have and 'f_f.ss01' in have:
                subs += f' sub f_f_{l} by f_f.ss01 {l};'
        extra += (f'feature ss01 {{ featureNames {{ name "Bauer\'s {", ".join(sorted(set(n[:-5].replace("_", "") for n in alt), key=len))}"; }}; '
                  f'{subs} }} ss01;\n')
        extra += 'feature salt { ' + ' '.join(f'sub {n[:-5]} by {n};' for n in alt if '_' not in n) + ' } salt;\n'
    fea = FEA.format(liga=liga, tnum=tnum, pnum=pnum, extra=extra)

    psname = FAMILY.replace(' ', '') + '-' + style
    VERSION = VERSIONS[style]
    fb = FontBuilder(UPM, isTTF=not otf)
    fb.setupGlyphOrder(order)
    cmap = {UNI[n]: n for n in order if n in UNI}
    for n, u in NATIVE_ACC.items(): cmap[u] = n
    for n, (_, _, u) in ACCENTED.items():
        if n in have: cmap[u] = n
    fb.setupCharacterMap(cmap)
    if otf:
        cs = {}
        for n in order:
            pen = T2CharStringPen(adv[n], None)
            draw(ReverseContourPen(pen), glyphs[n])
            cs[n] = pen.getCharString()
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
    bold = style == 'Bold'; italic = style == 'Italic'
    fb.setupNameTable({
        'familyName': FAMILY, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': f'{FAMILY} {style}',
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': 'Traced from Johannes Wagner and Bauersche Giesserei specimen cards of the foundry type cut from the Monotype Corporation\'s drawings of Stanley Morison\'s design (1961-64), photographed by Letterform Archive.',
        'description': 'A revival of a 1960s German foundry cutting of a newspaper type, with its short metal descenders, traced from its specimen cards.',
    })
    fsSel = (0x20 if bold else 0) | (0x01 if italic else 0) | (0x40 if style == 'Regular' else 0)
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=200, usWinAscent=1000, usWinDescent=330,
                sxHeight=int(round(XH)), sCapHeight=int(round(CAP)), usWeightClass=700 if bold else 400,
                achVendID='NONE', fsType=0, fsSelection=fsSel)
    fb.setupPost(italicAngle=-16.0 if italic else 0)
    if bold or italic:
        fb.font['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    fb.font['head'].fontRevision = float(VERSION)
    addOpenTypeFeaturesFromString(fb.font, fea)
    d = os.path.join(ROOT, 'fonts', 'otf' if otf else 'ttf')
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f'{psname}.{"otf" if otf else "ttf"}')
    fb.save(p)
    if not otf: autohint(p)
    print('wrote', os.path.relpath(p, ROOT), len(order), 'glyphs')

def autohint(path):
    """TrueType hinting by ttfautohint: aligns the baseline, x-height, cap height and stems to
    the pixel grid at small sizes (matters mainly on Windows at 1x).  The OTFs are left unhinted."""
    from ttfautohint import ttfautohint
    data = open(path, 'rb').read()
    out = ttfautohint(in_buffer=data, default_script='latn', fallback_script='latn',
                      hinting_range_min=8, hinting_range_max=50, increase_x_height=14,
                      )
    open(path, 'wb').write(out)

if __name__ == '__main__':
    for st in [a for a in sys.argv[1:] if a in ('Regular', 'Italic', 'Bold')] or ['Regular', 'Italic', 'Bold']:
        font(st, otf=True); font(st, otf=False)
