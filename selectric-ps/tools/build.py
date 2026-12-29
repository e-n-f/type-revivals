"""Build the Selectric PS fonts: each proportional-spacing element's characters averaged over the scans, traced,
and set on the machines' widths in 1/60-inch units.

    python3 tools/build.py [Arcadia Modern ...]   ->  fonts/otf/SelectricPS<Face>-<Style>.otf, fonts/ttf/...ttf

Needs build/occ-*.pkl from tools/read.py.

Scale: 100 font units to the 1/60-inch unit, so 6000 to the inch: at 1000 units to the em, set at 12 pt the
type prints at the typewriter's own size, and a line of 1000 units is single spacing (six lines to the inch).
A character keeps the place in its cell the scans show (but CENTRE's): x = 0 is the left edge of its cell.
"""
import sys, os, json, pickle, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'common'))
import trace
from level import level
from fontio import draw, autohint
from glyphs import Img, place, average_imgs
import sources as S
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.agl import UV2AGL

ROOT = os.path.join(HERE, '..')
BUILD = os.path.join(ROOT, 'build')
# Each font's version, in the head table and the name table.  Raise a font's version with every change to
# that font, or font managers treat the new file as a duplicate of the installed one (see CONTRIBUTING.md).
VERSIONS = {f: '1.002' for f in S.FACES}        # 1.001: parentheses and brackets centred (CENTRE); 1.002: levelled
NAMES = {'Arcadia': 'Arcadia', 'Boldface': 'Boldface', 'BoldfaceItalic': 'Boldface Italic', 'Essay': 'Essay',
         'EssayItalic': 'Essay Italic', 'Modern': 'Modern', 'Thesis': 'Thesis', 'Title': 'Title'}
ITALIC = {'BoldfaceItalic', 'EssayItalic'}
BOLD = {'Boldface', 'BoldfaceItalic'}
UPM = 1000
PER_UNIT = 100                        # font units to the 1/60-inch unit
SIGMA = 0.6                           # smoothing of the traced ink, in pixels of the scan
SPACE = 4                             # the word space, in units, for a face with no paragraph to measure it in
# Essay Italic's underscore didn't print on the page or in the catalogue: Essay's
BORROW = {'EssayItalic': {'_': 'Essay'}}
# Characters centred in their cells (by their ink's box), not where the fit put them. The parentheses and brackets
# are seen only in the lines of signs, always in the same order (* ( ) _ and ¼ [ :, ½ ] ;), where the scan fixes
# where their ink falls but not where their cells begin: the fit put both parentheses about 3/4 unit right of
# centre in every face, and both brackets about as far left, which set around text leaves them off balance
CENTRE = '()[]'
ALIAS = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0xA0: ' '}


def gname(ch):
    return UV2AGL.get(ord(ch), f'uni{ord(ch):04X}')


def shape(a):
    ys, xs = np.nonzero(a > 0.5)
    c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    return cv2.resize(c, (16, 20), interpolation=cv2.INTER_AREA).ravel()


def clean(occs):
    """drop prints of the wrong size or shape: broken (much less ink than the others), misplaced in their
    cells, or far from the median in width, height or shape (a neighbour's serif caught in it, a word matched
    to the wrong text)"""
    amount = [float((o['ink'] > 0.5).sum()) / o['k'] ** -2 for o in occs]
    most = float(np.median(amount)) if len(occs) >= 3 else max(amount)
    occs = [o for o, a in zip(occs, amount) if a >= 0.7 * most] or occs
    if len(occs) < 3: return occs
    def size(o): return o['w'] * o['k'], (o['bottom'] - o['top']) * o['k']
    def centre(o):
        ys, xs = np.nonzero(o['ink'] > 0.5)
        return ((o['X0'] + xs.mean() - o['x0']) * o['k'], (o['Y0'] + ys.mean() - o['base']) * o['k'])
    cs = np.array([centre(o) for o in occs]); med = np.median(cs, 0)
    occs = [o for o, c in zip(occs, cs) if np.hypot(*(c - med)) <= 40] or occs      # 40 units: 2 px of the page
    if len(occs) < 3: return occs
    sz = np.array([size(o) for o in occs]); w, h = np.median(sz, 0)
    occs = [o for o, (a, b) in zip(occs, sz) if abs(a - w) < 0.2 * w + 10 and abs(b - h) < 0.2 * h + 10] or occs
    if len(occs) < 3: return occs
    sh = np.array([shape(o['ink']) for o in occs]); m = np.median(sh, 0)
    d = np.sqrt(((sh - m) ** 2).mean(1)); cut = np.median(d) * 2.5 + 0.02
    return [o for o, x in zip(occs, d) if x <= cut] or occs


def median_imgs(ims):
    """images aligned (as average_imgs does), then their median with three or more: a neighbour's serif in
    one print doesn't show"""
    if len(ims) < 3: return average_imgs(ims)
    mean = average_imgs(ims)
    # align each to the mean by the same phase correlation, then take the median of the aligned stack
    W, H = mean.ink.shape[1], mean.ink.shape[0]
    win = cv2.createHanningWindow((W, H), cv2.CV_32F)
    stack = []
    for i in ims:
        M = np.float32([[1, 0, i.x0 - mean.x0], [0, 1, mean.top - i.top]])
        a = cv2.warpAffine(i.ink, M, (W, H), flags=cv2.INTER_LINEAR)
        (dx, dy), _ = cv2.phaseCorrelate(a, mean.ink, win)
        if abs(dx) > 0.06 * W or abs(dy) > 0.06 * H: dx = dy = 0
        stack.append(cv2.warpAffine(i.ink, M + np.float32([[0, 0, dx], [0, 0, dy]]), (W, H), flags=cv2.INTER_LINEAR))
    return Img(np.median(stack, 0).astype(np.float32), mean.x0, mean.top)


def thickness(a, level=0.5):
    """a stroke's mean thickness, in font units: twice the ink's area over its outline's length"""
    m = (a > level).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    per = sum(cv2.arcLength(c, True) for c in cs)
    return 2.0 * float(m.sum()) / per if per else 0.0


def to_thickness(im, T):
    """the image rescaled so that the level at which its strokes are T thick becomes 0.5"""
    lo, hi = 0.2, 0.9
    if thickness(im.ink, hi) > T: lv = hi
    elif thickness(im.ink, lo) < T: lv = lo
    else:
        for _ in range(20):
            mid = (lo + hi) / 2
            if thickness(im.ink, mid) > T: lo = mid
            else: hi = mid
        lv = (lo + hi) / 2
    return at_level(im, lv), lv


def at_level(im, lv):
    lv = min(lv, 0.67 * float(im.ink.max()))         # a light print (an underscore) is not faded away
    return Img(np.clip(im.ink * (0.5 / lv), 0, 1).astype(np.float32), im.x0, im.top)


def build(face):
    data = pickle.load(open(os.path.join(BUILD, f'occ-{face}.pkl'), 'rb'))
    widths = data['widths']
    by = {}
    for o in data['occ']: by.setdefault(o['ch'], []).append(o)
    # the catalogue prints a little lighter than the Electronic 50's page: every print is set to the stroke
    # thickness of the page's letters (or, for a face only in the catalogue, of its own) before they are
    # averaged.  A letter is set by its own strokes; a sign (whose strokes are too short to measure: dots,
    # commas) at the median level its line's letters were set at
    page = [o for o in data['occ'] if o['scan'] == S.WHEEL and o['ch'].isalnum()] or \
           [o for o in data['occ'] if o['ch'].isalnum()]
    T = float(np.median([thickness(place(o, o['k']).ink) for o in page]))
    placed, levels = {}, {}
    for o in data['occ']:
        if o['ch'].isalnum():
            placed[id(o)], lv = to_thickness(place(o, o['k']), T)
            levels.setdefault((o['scan'], o['line']), []).append(lv)
    for o in data['occ']:
        if not o['ch'].isalnum():
            lv = float(np.median(levels.get((o['scan'], o['line'])) or
                                 [v for (sc, _), l in levels.items() if sc == o['scan'] for v in l]))
            placed[id(o)] = at_level(place(o, o['k']), lv)
    ims, counts = {}, {}
    for ch, occs in by.items():
        # the catalogue's prints only for a character the page doesn't show: they sit a little differently in
        # their cells, and print lighter and a little smaller, so that averaged with the page's they blur
        occs = clean([o for o in occs if o['scan'] == S.WHEEL] or occs)
        counts[ch] = len(occs)
        ims[ch] = median_imgs([placed[id(o)] for o in occs])
        # (the average of prints a little out of register is a little thinner: the letter set again)
        if ch.isalnum() and len(occs) > 1: ims[ch], _ = to_thickness(ims[ch], T)
    # a character a face's prints lack, taken from a face that has it (a plain bar is the same in both)
    for ch, other in BORROW.get(face, {}).items():
        if ch not in ims:
            od = pickle.load(open(os.path.join(BUILD, f'occ-{other}.pkl'), 'rb'))
            occs = clean([o for o in od['occ'] if o['ch'] == ch])
            ims[ch] = median_imgs([place(o, o['k']) for o in occs]); counts[ch] = len(occs)
            by[ch] = occs
    k = float(np.median([o['k'] for o in data['occ']]))
    glyphs, adv = {}, {}
    for ch, im in ims.items():
        segs = trace.trace(im.ink, SIGMA * k)
        glyphs[gname(ch)] = [[(s[0],) + tuple((q[0] + im.x0, q[1] + im.top) for q in s[1:]) for s in c]
                             for c in segs]
        adv[gname(ch)] = widths[ch] * PER_UNIT
        if ch in CENTRE:
            bp = BoundsPen(None); draw(bp, glyphs[gname(ch)]); x0, _, x1, _ = bp.bounds
            dx = adv[gname(ch)] / 2 - (x0 + x1) / 2
            glyphs[gname(ch)] = [[(s[0],) + tuple((q[0] + dx, q[1]) for q in s[1:]) for s in c]
                                 for c in glyphs[gname(ch)]]
    space = int(round(data['space'])) if data['space'] else SPACE
    moved = level(glyphs, gname)      # each letter and figure levelled on its line (common/level.py)
    glyphs['space'] = []; adv['space'] = space * PER_UNIT
    glyphs['.notdef'] = [[('L', (50, 0), (50, 600)), ('L', (50, 600), (450, 600)), ('L', (450, 600), (450, 0)),
                          ('L', (450, 0), (50, 0))]]
    adv['.notdef'] = 500
    cmap = {ord(ch): gname(ch) for ch in by}
    cmap[0x20] = 'space'
    for u, ch in ALIAS.items():
        if ch == ' ' or ch in by: cmap[u] = 'space' if ch == ' ' else gname(ch)
    def top_of(n):
        bp = BoundsPen(None); draw(bp, glyphs[n]); return bp.bounds[3] if bp.bounds else 0
    xh, cap = top_of('x'), top_of('H')
    once = ''.join(sorted(c for c, n in counts.items() if n < 2))
    print(f'{face}: {len(by)} characters; cap height {cap:.0f}, x-height {xh:.0f}; space {space}; seen once: {once}')
    print('   levelled:', ' '.join(f'{c}{d:+.0f}' for c, d in moved.items() if abs(d) >= 5))
    return glyphs, adv, cmap, dict(cap=cap, xh=xh, counts=counts, slant=data['slant'])


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family = 'Selectric PS ' + NAMES[face]; style = 'Italic' if face in ITALIC else 'Regular'
    full = family if style == 'Regular' or family.endswith(' ' + style) else f'{family} {style}'
    psname = 'SelectricPS' + face + '-' + style
    VERSION = VERSIONS[face]
    order = ['.notdef', 'space'] + sorted(n for n in glyphs if n not in ('.notdef', 'space'))
    fb = FontBuilder(UPM, isTTF=not otf)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    if otf:
        cs = {}
        for n in order:
            pen = T2CharStringPen(adv[n], None); draw(ReverseContourPen(pen), glyphs[n]); cs[n] = pen.getCharString()
        fb.setupCFF(psname, {'FullName': full, 'FamilyName': family,
                             'Weight': 'Bold' if face in BOLD else 'Regular'}, cs, {})
    else:
        gl = {}
        for n in order:
            pen = TTGlyphPen(None); draw(pen, glyphs[n], quad=True); gl[n] = pen.glyph()
        fb.setupGlyf(gl)
    lsb = {}; ymax = 0; ymin = 0; lmin = 0
    for n in order:
        bp = BoundsPen(None); draw(bp, glyphs[n], quad=not otf)
        lsb[n] = int(np.floor(bp.bounds[0])) if bp.bounds else 0
        if bp.bounds:
            ymin = min(ymin, bp.bounds[1]); ymax = max(ymax, bp.bounds[3])
            if len(n) == 1 and n.isalpha(): lmin = min(lmin, bp.bounds[1])
    fb.setupHorizontalMetrics({n: (adv[n], lsb[n]) for n in order})
    # single spacing, six lines to the inch: 1000 units, at 12 pt
    desc = int(np.floor(lmin)); asc = 1000 + desc
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
    fb.setupNameTable({
        'familyName': family, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': full,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': 'Traced from IBM type style catalogues (about 1980).',
        'description': f'A revival of the proportional-spacing typewriter element {NAMES[face]} (Mag Card '
                       f'Executive, Electronic Typewriter 50, Selectric System/2000), traced from its specimens.',
    })
    italic = style == 'Italic'; bold = face in BOLD
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(info['xh'])), sCapHeight=int(round(info['cap'])),
                usWeightClass=700 if bold else 400, achVendID='NONE', fsType=0,
                fsSelection=(0x01 if italic else 0) | (0x20 if bold else 0) | (0x40 if not (italic or bold) else 0) | 0x80,
                version=4)
    fb.setupPost(isFixedPitch=0, italicAngle=-info['slant'] if italic else 0)
    fb.font['head'].macStyle = (2 if italic else 0) | (1 if bold else 0)
    fb.font['head'].fontRevision = float(VERSION)
    d = os.path.join(ROOT, 'fonts', 'otf' if otf else 'ttf')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f'{psname}.{"otf" if otf else "ttf"}')
    fb.save(path)
    if not otf: autohint(path)
    print('  wrote', os.path.relpath(path, ROOT), len(order), 'glyphs')


if __name__ == '__main__':
    for face in [a for a in sys.argv[1:] if a in VERSIONS] or list(VERSIONS):
        data = build(face)
        font(face, True, data); font(face, False, data)
