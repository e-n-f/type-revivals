"""Build the Selectric fonts: each Selectric typewriter face's characters averaged over the scans, traced, and set in the
typewriter's fixed cells.

    python3 tools/build.py [Courier72 Orator ...]   ->  fonts/otf/Selectric<Face>-Regular.otf, fonts/ttf/...ttf

Needs build/occ-*.pkl from tools/read.py.

Every character is 600 font units wide, at 1000 to the em: a 10-pitch face set at 12 pt, a 12-pitch face at
10 pt, or a 15-pitch face at 8 pt, prints at the typewriter's own size (1/10, 1/12 or 1/15 inch to the character).  A character keeps the
place in its cell the scans show: x = 0 at the cell's centre on the scan is x = 300 in the font.
"""
import sys, os, json, pickle, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'common'))
import trace
from level import level
from fontio import draw, autohint
from glyphs import Img, place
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
# (one version up for the levelling of every face but Script and Olde World: common/level.py)
VERSIONS = {f: '1.004' for f in S.FACES}
VERSIONS.update(ANSIOCR='1.004', AN3360='1.003', BookfaceAcademic72='1.005', LargeElite72='1.005',
                PrintingPublishing2='1.002', PolygoPica='1.001', PolygoElite='1.002', Script='1.003')
VERSIONS.update(Courier12Italic='1.005', LightItalic='1.005')   # full names without "Italic Italic"
NEW = ['AutoElite', 'OCRB', 'OratorLA', 'Presentor', 'PrintingPublishing3', 'Artisan10', 'Courier15', 'Gothic15',
       'Prestige15', 'Micro', 'OldeWorld', 'Rhetoric']
VERSIONS.update({f: '1.001' for f in NEW}, OldeWorld='1.000')       # from the later catalogues
VERSIONS['Gothic15'] = '1.002'                                       # (its signs set down on the line)
NAMES = {'Advocate': 'Advocate', 'BookfaceAcademic72': 'Bookface Academic 72', 'Courier72': 'Courier 72',
         'Delegate': 'Delegate', 'Pica72': 'Pica 72', 'PrestigePica72': 'Prestige Pica 72', 'Adjutant': 'Adjutant',
         'Artisan12': 'Artisan 12', 'Courier12': 'Courier 12', 'Courier12Italic': 'Courier 12 Italic',
         'Elite72': 'Elite 72', 'LargeElite72': 'Large Elite 72', 'LetterGothic': 'Letter Gothic',
         'PrestigeElite72': 'Prestige Elite 72', 'Scribe': 'Scribe', 'Manifold72': 'Manifold 72', 'Orator': 'Orator',
         'DualGothic': 'Dual Gothic', 'LightItalic': 'Light Italic', 'Script': 'Script', 'ANSIOCR': 'ANSI OCR',
         'AN3360': 'AN3 360', 'PrintingPublishing2': 'Printing and Publishing 2',
         'PolygoPica': 'Polygo Pica', 'PolygoElite': 'Polygo Elite',
         'AutoElite': 'Auto Elite', 'OCRB': 'OCR B', 'OratorLA': 'Orator LA', 'Presentor': 'Presentor',
         'PrintingPublishing3': 'Printing and Publishing 3', 'Artisan10': 'Artisan 10', 'Courier15': 'Courier 15',
         'Gothic15': 'Gothic 15', 'Prestige15': 'Prestige 15', 'Micro': 'Micro', 'OldeWorld': 'Olde World',
         'Rhetoric': 'Rhetoric'}
ITALIC = {'Courier12Italic': -12.0, 'LightItalic': -12.0, 'Script': -10.0}
CAPS_ONLY = {'Manifold72'}            # the lower-case keys type the capitals
# Faces not levelled on their lines (common/level.py): Script's joined letters and Olde World's blackletter have no
# flat feet or tops to level by
UNLEVELLED = {'Script', 'OldeWorld'}
# Faces whose lower-case keys type small capitals (or capitals), levelled on their own lines
SMALL_CAPS = {'AN3360', 'Orator', 'Rhetoric'} | CAPS_ONLY
UPM, ADV = 1000, 600
SIGMA = 0.6                           # smoothing of the traced ink, in pixels of the scan
MAXSHIFT = 120                        # the largest correction registration may make, in font units (10 px)
# typographic quotes typed with the typewriter's straight ones
ALIAS = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0xA0: ' '}
# OCR-A's special symbols are also on the ASCII keys OCR-A puts them on
KEYS = {'ANSIOCR': {'!': '⑁', '@': '⑂', '#': '⑃', '^': '█'},
        'PrintingPublishing2': {'_': '—'}}           # its long dash is on the underscore key


def gname(ch):
    return UV2AGL.get(ord(ch), f'uni{ord(ch):04X}')


def shape(a):
    ys, xs = np.nonzero(a > 0.5)
    c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    import cv2
    return cv2.resize(c, (16, 20), interpolation=cv2.INTER_AREA).ravel()


def clean(occs):
    """drop occurrences of the wrong size or shape (a cell misread, a character damaged).  A paragraph's
    occurrence must look like the character's print in the alphabet lines, whose places are certain (a word
    matched to the wrong text has the right length but other letters); then any far from the median in width,
    height or normalized shape go too"""
    # a broken print (part of the character too faint to print) has much less ink than a whole one
    amount = [float((o['ink'] > 0.5).sum()) for o in occs]
    # (with three or more, than the median: the heaviest may be one with a neighbour's serif caught in it)
    most = float(np.median(amount)) if len(occs) >= 3 else max(amount)
    occs = [o for o, a in zip(occs, amount) if a >= 0.75 * most] or occs
    # a print far from where the others sit in their cells (its line's cells misplaced): with three or more,
    # drop any more than 6 px from their median place
    if len(occs) >= 3:
        def centre(o):
            ys, xs = np.nonzero(o['ink'] > 0.5)
            return (o['X0'] + xs.mean() - o['x0'], o['Y0'] + ys.mean() - o['base'])
        cs = np.array([centre(o) for o in occs]); med = np.median(cs, 0)
        occs = [o for o, c in zip(occs, cs) if np.hypot(*(c - med)) <= 6] or occs
    # (with three paragraph prints or more, the median below judges the alphabet-line prints too: they may be
    # the ones that are off, touching their neighbours in the line)
    refs = [o for o in occs if o.get('ref')]
    if refs and len(occs) - len(refs) < 3:
        r = refs[0]; rs = shape(r['ink']); rh = r['bottom'] - r['top']
        occs = [o for o in occs if o.get('ref') or
                (float(np.sqrt(((shape(o['ink']) - rs) ** 2).mean())) < 0.3
                 and abs(o['bottom'] - o['top'] - rh) < 0.25 * rh + 2)]
    if len(occs) < 3: return occs
    w = np.median([o['w'] for o in occs]); h = np.median([o['bottom'] - o['top'] for o in occs])
    occs = [o for o in occs if abs(o['w'] - w) < 0.25 * w + 2 and abs(o['bottom'] - o['top'] - h) < 0.25 * h + 2] or occs
    if len(occs) < 3: return occs
    sh = np.array([shape(o['ink']) for o in occs]); med = np.median(sh, 0)
    d = np.sqrt(((sh - med) ** 2).mean(1)); cut = np.median(d) * 2.5 + 0.02
    return [o for o, x in zip(occs, d) if x <= cut] or occs


def register(occs, k):
    """shift each occurrence to fit the character's alphabet-line print (sharper to align to than a blurred
    mean): by phase correlation of the two, placed in font units, on a common canvas.  A shift is kept only if
    it makes the two prints overlap better than they did (phase correlation can jump by a stem's width on an
    H or an m).  Then all are moved together by the median shift, so that the character sits where most of its
    prints put it, not where its one alphabet-line print happened to fall"""
    from glyphs import place
    import cv2
    refs = [o for o in occs if o.get('ref')] or occs[:1]     # (or, if clean() dropped those, any)
    if len(occs) < 2: return occs
    r = place(refs[0], k)
    shifts = []
    for o in occs:
        if o is refs[0]: shifts.append((0.0, 0.0)); continue
        im = place(o, k)
        x0 = min(r.x0, im.x0); top = max(r.top, im.top)
        W = int(max(r.x0 + r.ink.shape[1], im.x0 + im.ink.shape[1]) - x0) + 40
        H = int(top - min(r.top - r.ink.shape[0], im.top - im.ink.shape[0])) + 40
        def put(a, dx=0.0, dy=0.0):
            M = np.float32([[1, 0, a.x0 - x0 + 20 + dx], [0, 1, top - a.top + 20 + dy]])
            return cv2.warpAffine(a.ink, M, (W, H), flags=cv2.INTER_LINEAR)
        (dx, dy), resp = cv2.phaseCorrelate(put(im), put(r), cv2.createHanningWindow((W, H), cv2.CV_32F))
        # only small corrections: the baseline fit already places a print within a few pixels, and phase
        # correlation can't tell a shift along a long stem (a T's crossbar would end up anywhere)
        if abs(dx) > MAXSHIFT or abs(dy) > MAXSHIFT: shifts.append((0.0, 0.0)); continue
        ref = put(r)
        def overlap(a): return float((a * ref).sum() / (np.sqrt((a * a).sum() * (ref * ref).sum()) + 1e-9))
        if overlap(put(im, dx, dy)) <= overlap(put(im)): shifts.append((0.0, 0.0)); continue
        shifts.append((dx, dy))
    mx, my = np.median([d[0] for d in shifts]), np.median([d[1] for d in shifts])
    # move each occurrence by its shift, less the median: X0 and Y0 are in scan pixels, y down
    return [dict(o, X0=o['X0'] + (dx - mx) / k, Y0=o['Y0'] + (dy - my) / k) for o, (dx, dy) in zip(occs, shifts)]


def average(occs, k):
    """the occurrences, placed and registered, averaged as they are (no further alignment)"""
    ims = [place(o, k) for o in occs]
    if len(ims) == 1: return ims[0]
    import cv2
    x0 = min(i.x0 for i in ims); top = max(i.top for i in ims)
    x1 = max(i.x0 + i.ink.shape[1] for i in ims); bot = min(i.top - i.ink.shape[0] for i in ims)
    W, H = int(np.ceil(x1 - x0)) + 2, int(np.ceil(top - bot)) + 2
    stack = [cv2.warpAffine(i.ink, np.float32([[1, 0, i.x0 - x0], [0, 1, top - i.top]]), (W, H),
                            flags=cv2.INTER_LINEAR) for i in ims]
    # the median, with three or more: a neighbour's serif caught in one print or two (the v beside the w of
    # an alphabet line) doesn't show, as it would faintly in a mean
    return Img((np.median if len(stack) >= 3 else np.mean)(stack, 0).astype(np.float32), x0, top)


# Fractions whose numerator is damaged in every print, taken from another fraction of the same element (the
# numerator 1 is the same): Bookface Academic's ¼, whose 1 is merged with the g of the line above it.
NUMERATOR_FROM = {'BookfaceAcademic72': {'¼': '½'}}


def numerator_from(frac, src):
    """frac with src's numerator: everything above the fraction bar replaced, lined up by the bar's top and,
    sideways, by the numerator's stem just above the bar (below any damage)"""
    def bar(im):
        w = (im.ink > 0.5).sum(1); rows = np.nonzero(w > 0.6 * w.max())[0]
        # the bar: the widest rows below the image's middle (the numerator's foot serif is narrower)
        rows = rows[rows > 0.35 * im.ink.shape[0]]
        return int(rows.min())                                  # its top row
    def stem(im, row):
        cols = np.nonzero(im.ink[row] > 0.5)[0]; return im.x0 + (cols.min() + cols.max()) / 2
    bf, bs = bar(frac), bar(src)
    # the stem's middle a third of the way up from the bar to the top of the numerator (above the foot serif)
    rf, rs = bf - max(4, bf // 3), bs - max(4, bs // 3)
    dx = stem(frac, rf) - stem(src, rs)
    dy = (frac.top - bf) - (src.top - bs)                        # moves src's bar top onto frac's
    gap = 6                                                      # rows above the bar that stay frac's
    out = frac.ink.copy(); out[:bf - gap] = 0
    num = src.ink[:bs - gap]
    import cv2
    M = np.float32([[1, 0, src.x0 + dx - frac.x0], [0, 1, (frac.top - src.top) - dy]])
    placed = cv2.warpAffine(np.pad(num, ((0, src.ink.shape[0] - num.shape[0]), (0, 0))), M,
                            (out.shape[1], out.shape[0]), flags=cv2.INTER_LINEAR)
    # the numerator may reach above the frac image's top: grow the canvas upwards
    return Img(np.maximum(out, placed), frac.x0, frac.top)


# Faces whose prints come from sources of different weights (Polygo's element prints are heavier than its
# specimen sheet's, and its averages of the two are softer than either): every letter and figure is set to the
# stroke thickness of the prints in this one, taken at the level of its averaged ink that gives it
STROKE_FROM = {'PolygoPica': 'selectric-e-10.jpg', 'PolygoElite': 'selectric-e-12.jpg'}


# Characters left out of a face.  (Polygo Elite's $ @ £ * + ¼ ½ ¾, once printed nowhere but in the brochure's
# halftone, are now from GP Technologies' catalogue)
OMIT = {}
# Prints not used for a character: the hyphen of Polygo Pica's element print, a short oval twice as thick as
# the hyphens of the brochure's text and keyboard.  (Polygo Elite's brochure is a halftone, its hyphens too faint)
# Faces whose capitals are all of one height by design (OCR B, a standard drawn for machine reading), each print
# scaled about its foot to its group's median height: their prints varied by 5 % (D 569 units, T 628)
EVEN_CAPS = {'OCRB'}
CAP_GROUPS = ('ABDEFHIKLMNPRTXYZ', 'CGOS')      # flat-topped and flat-footed; round at both ends


def scaled(im, f):
    """im scaled by f about the middle of its ink's foot"""
    b = im.bbox(); H, W = im.ink.shape
    pad = int(np.ceil(max(H, W) * max(0.0, f - 1))) + 2
    cx, cy = (b[0] + b[2]) / 2 - im.x0 + pad, im.top - b[1] + pad
    M = np.float32([[f, 0, cx * (1 - f)], [0, f, cy * (1 - f)]])
    ink = np.pad(im.ink, pad)
    return Img(cv2.warpAffine(ink, M, (ink.shape[1], ink.shape[0]), flags=cv2.INTER_LINEAR), im.x0 - pad, im.top + pad)


def even_caps(ims):
    """ims with each CAP_GROUPS capital scaled to its group's median height"""
    for group in CAP_GROUPS:
        hs = {c: ims[c].bbox()[3] - ims[c].bbox()[1] for c in group if c in ims}
        if len(hs) < 3: continue
        med = float(np.median(list(hs.values())))
        for c, h in hs.items(): ims[c] = scaled(ims[c], med / h)
    return ims


# A character moved across its cell (font units, right): AN3 360's small capital j sat 45 units right of its J,
# where its other small capitals sit within a few units of their capitals; Prestige Elite 72's t 70 units left
# of where Prestige Pica 72's sits
SHIFT = {('AN3360', 'j'): -45, ('PrestigeElite72', 't'): 65}
# A character moved down after levelling (font units), where its levelling class misleads: OCR B's Q, whose bowl
# stands off the baseline and whose tail ends on it, as its prints show, had been levelled by its top to 26
# units over the line
DROP = {('OCRB', 'Q'): 26}
# and Gothic 15's signs, typed 3-6 px (about 50 units) above its capitals' line in the specimen: its ! and its Z
# beside it stand 3 px apart, and its . : ? stood 49-64 units off the font's line, its - above the x-height
DROP.update({('Gothic15', c): 50 for c in S.SIGNS15})
# Polygo Elite's = of the element print: its bars thinner and closer than the catalogue's clear print's, the two
# averaged into a faint pair
NOT_FROM = {('PolygoPica', '-'): 'selectric-f-polygo-pica.jpg', ('PolygoElite', '='): 'selectric-f-polygo-elite.jpg'}


def thickness(a, level=0.5):
    """the mean stroke thickness of ink a at a level: twice its area over its outline's length"""
    import cv2
    m = (a > level).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    per = sum(cv2.arcLength(c, True) for c in cs)
    return 2 * float(m.sum()) / per if per else 0.0


def to_thickness(im, T):
    """im at the level of its ink (from 0.3 to 0.95) whose strokes are T thick, that level made 0.5.  (A letter
    printed only in the heavy element print needs a high one)"""
    lo, hi = 0.3, 0.95                      # thickness falls as the level rises
    for _ in range(20):
        mid = (lo + hi) / 2
        if thickness(im.ink, mid) > T: lo = mid
        else: hi = mid
    return at_level(im, (lo + hi) / 2), (lo + hi) / 2


def at_level(im, lv):
    return Img(np.clip(im.ink * 0.5 / lv, 0, 1).astype(np.float32), im.x0, im.top)


# Letters and figures with no dot or mark of their own: a small or faint piece of ink wholly above or below the
# letter is a speck of the page (a smudge above OCR B's X), not part of it
UNDOTTED = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghklmnopqrstuvwxyz0123456789')


def unspecked(im):
    """im without small or faint pieces (under a twentieth of its ink, or never above 60 % ink) lying wholly
    above or below its largest piece"""
    # (pieces at a third of full ink: a speck at half ink exactly, which the tracer outlines, counts)
    ps = im.parts(1 / 3)
    if len(ps) < 2: return im
    main = ps[0].bbox(1 / 3); total = float((im.ink > 1 / 3).sum())
    keep = [q for q in ps[1:] if not (((q.ink > 1 / 3).sum() < total / 20 or q.ink.max() <= 0.6)
                                      and (q.bbox(1 / 3)[1] >= main[3] or q.bbox(1 / 3)[3] <= main[1]))]
    if len(keep) == len(ps) - 1: return im
    ink = ps[0].ink.copy()
    for q in keep: ink = np.maximum(ink, q.ink)
    return Img(ink, im.x0, im.top)


def build(face):
    data = pickle.load(open(os.path.join(BUILD, f'occ-{face}.pkl'), 'rb'))
    p = float(np.median([q for q, _ in data['pitches']])); pitch = data['pitches'][0][1]
    k = ADV / p                                   # font units per scan pixel
    by = {}
    for o in data['occ']:
        if o['ch'] in OMIT.get(face, '') or NOT_FROM.get((face, o['ch'])) == o['scan']: continue
        by.setdefault(o['ch'], []).append(o)
    glyphs, adv, counts = {}, {}, {}
    ims = {}
    for ch, occs in by.items():
        # a coarse print (Polygo's brochure, at a quarter of the resolution) only for a character with no other
        occs = [o for o in occs if o.get('hi', True)] or occs
        occs = register(clean(occs), k); counts[ch] = len(occs)
        ims[ch] = average(occs, k)
    if face in STROKE_FROM:
        T = float(np.median([thickness(place(o, k).ink) for o in data['occ']
                             if o['scan'] == STROKE_FROM[face] and o['ch'].isalnum()]))
        levels = {}
        for ch in ims:
            if ch.isalnum(): ims[ch], levels[ch] = to_thickness(ims[ch], T)
        # the signs, whose strokes are too short to measure (dots, commas), at the letters' median level
        lv = float(np.median(list(levels.values())))
        for ch in ims:
            if not ch.isalnum(): ims[ch] = at_level(ims[ch], lv)
    if face in EVEN_CAPS: ims = even_caps(ims)
    for frac, src in NUMERATOR_FROM.get(face, {}).items():
        ims[frac] = numerator_from(ims[frac], ims[src])
    for ch, im in ims.items():
        if ch in UNDOTTED and face not in UNLEVELLED and unspecked(im) is not im:
            im = unspecked(im); print(f'   {ch}: a speck removed')
        segs = trace.trace(im.ink, SIGMA * k)
        x0 = im.x0 + ADV / 2 + SHIFT.get((face, ch), 0)
        glyphs[gname(ch)] = [[(s[0],) + tuple((q[0] + x0, q[1] + im.top) for q in s[1:]) for s in c] for c in segs]
        adv[gname(ch)] = ADV
    if face not in UNLEVELLED:
        moved = level(glyphs, gname, small_caps=face in SMALL_CAPS)
        print('   levelled:', ' '.join(f'{c}{d:+.0f}' for c, d in moved.items() if abs(d) >= 5))
    for (f, ch), dy in DROP.items():
        if f == face and gname(ch) in glyphs:
            glyphs[gname(ch)] = [[(s[0],) + tuple((q[0], q[1] - dy) for q in s[1:]) for s in c]
                                 for c in glyphs[gname(ch)]]
    glyphs['space'] = []; adv['space'] = ADV
    glyphs['.notdef'] = [[('L', (100, 0), (100, 600)), ('L', (100, 600), (500, 600)), ('L', (500, 600), (500, 0)),
                          ('L', (500, 0), (100, 0))]]
    adv['.notdef'] = ADV
    cmap = {ord(ch): gname(ch) for ch in by}
    if face in CAPS_ONLY:
        for c in S.LC: cmap[ord(c)] = gname(c.upper())
    for key, ch in KEYS.get(face, {}).items():
        if ch in by: cmap[ord(key)] = gname(ch)
    cmap[0x20] = 'space'
    for u, ch in ALIAS.items():
        if ch == ' ' or ch in by: cmap[u] = 'space' if ch == ' ' else gname(ch)
    def top_of(n):
        bp = BoundsPen(None); draw(bp, glyphs[n]); return bp.bounds[3] if bp.bounds else 0
    xh = top_of('x') if 'x' in glyphs and face not in CAPS_ONLY else top_of('X') * 0.7
    cap = top_of('H')
    rare = {c: n for c, n in counts.items() if n < 2}
    print(f'{face}: {len(by)} characters, pitch {p:.2f} px (1/{pitch} inch); cap height {cap:.0f};'
          f' seen once: {"".join(sorted(rare))}')
    return glyphs, adv, cmap, dict(pitch=pitch, cap=cap, xh=xh, counts=counts)


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family = 'Selectric ' + NAMES[face]; style = 'Italic' if face in ITALIC else 'Regular'
    # the full name: the family's own, with the style unless the family already ends in it ("Light Italic")
    full = family if style == 'Regular' or family.endswith(' ' + style) else f'{family} {style}'
    psname = 'Selectric' + face + '-' + style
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
                             'Weight': 'Regular', 'isFixedPitch': True}, cs, {})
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
    # single spacing, six lines to the inch: 12 pt, which is 1000 units at 12 pt (10 pitch), 1200 at 10 pt (12
    # pitch) or 1500 at 8 pt (15 pitch)
    line = {10: 1000, 12: 1200, 15: 1500}[info['pitch']]
    desc = int(np.floor(lmin)); asc = line + desc
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)

    fb.setupNameTable({
        'familyName': family, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': full,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': 'Traced from Selectric typewriter type style brochures (1970s).',
        'description': f'A revival of the Selectric typewriter face {NAMES[face]} ({info["pitch"]} pitch), '
                       f'traced from its specimens.',
    })
    italic = style == 'Italic'
    from fontTools.ttLib.tables.O_S_2f_2 import Panose
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(info['xh'])), sCapHeight=int(round(info['cap'])), usWeightClass=400,
                achVendID='NONE', fsType=0, fsSelection=(0x01 if italic else 0x40) | 0x80, version=4,
                panose=dict(bFamilyType=2, bSerifStyle=0, bWeight=0, bProportion=9, bContrast=0,   # monospaced
                            bStrokeVariation=0, bArmStyle=0, bLetterForm=0, bMidline=0, bXHeight=0))
    fb.setupPost(isFixedPitch=1, italicAngle=ITALIC.get(face, 0))
    if italic: fb.font['head'].macStyle = 2
    fb.font['head'].fontRevision = float(VERSION)
    d = os.path.join(ROOT, 'fonts', 'otf' if otf else 'ttf')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f'{psname}.{"otf" if otf else "ttf"}')
    fb.save(path)
    if not otf: autohint(path)
    print('  wrote', os.path.relpath(path, ROOT), len(order), 'glyphs')


if __name__ == '__main__':
    p = os.path.join(BUILD, 'fonts.json')
    infos = json.load(open(p)) if os.path.exists(p) else {}
    for face in [a for a in sys.argv[1:] if a in VERSIONS] or list(VERSIONS):
        data = build(face)
        font(face, True, data); font(face, False, data)
        infos[face] = dict(pitch=data[3]['pitch'], cap=data[3]['cap'])
    json.dump(infos, open(p, 'w'), indent=1)
