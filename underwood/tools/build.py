"""Build the Underwood fonts: each Olivetti Underwood typewriter face's characters averaged over the catalogue's
sample, traced, and set in the typewriter's fixed cells.

    python3 tools/build.py [Bulletin Microtype ...]   ->  fonts/otf/Underwood<Face>-Regular.otf, fonts/ttf/...ttf

Needs build/occ-*.pkl from tools/read.py.

Every character is 600 font units wide, at 1000 to the em: a face of p characters to the inch set at 120/p pt
(a 10-pitch face at 12 pt, a 12-pitch face at 10 pt, a 6-pitch one at 20 pt, a 16-pitch one at 7.5 pt) prints
at the typewriter's own size.  A character keeps the place in its cell the scan shows: x = 0 at the cell's
centre on the scan is x = 300 in the font.
"""
import sys, os, json, pickle, re, numpy as np, cv2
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
# the catalogue's names, from the faces' keys ("EliteGothicHeavyFace10" is the 10-pitch Elite Gothic Heavy Face)
NAMES = {f: re.sub(r'(?<=[a-z])(?=[A-Z0-9])', ' ', f) for f in list(S.AVS) + list(S.FACES)}
NAMES.update(EliteGothicHeavyFace10='Elite Gothic Heavy Face 10', PicaGothicShiftless='Pica Gothic Shiftless')
# Each font's version, in the head table and the name table.  Raise a font's version with every change to
# that font, or font managers treat the new file as a duplicate of the installed one (see CONTRIBUTING.md).
# (in the README's order: the AVS faces, then the monospaced ones, each alphabetically by name)
VERSIONS = {f: '1.000' for group in (S.AVS, S.FACES) for f in sorted(group, key=lambda f: NAMES[f].lower())}
# (the AVS faces' sign lines read again: they had been read a character out of step)
VERSIONS.update(dict.fromkeys(S.AVS, '1.001'))
VERSIONS['CondensedMicrotype'] = '1.002'           # (its P, B and j turned upright; its line spacing restored)
# (a neighbour's ink taken out of prints seen once or twice, the x's serif flags among it; Pica Gothic Shiftless's
# figures set on the line; the baselines of lines with old-style figures fitted without their hanging feet)
VERSIONS.update(dict.fromkeys(['DistinctivePica', 'WideElite', 'Stymie', 'Comet', 'PicaGothicShiftless', 'RomanGothic', 'EliteCorrespondenceGothic', 'EsteemPica', 'WideEliteVictoria', 'PicaVictoria', 'Italic', 'Microtype', 'DistinctiveElite', 'UniversalElite', 'EliteGothic', 'EliteGothicHeavyFace', 'EliteStymieHeavyFace', 'FinancialGothicHeavyFace', 'SansSerifElite', 'Voyager', 'EsteemElite', 'EliteVictoria', 'EliteItalic', 'ExtraCondensedEliteGothic'], '1.001'))
VERSIONS['CondensedMicrotype'] = '1.003'
# (the x's flag, the rest of the w's arm, taken out by the x's symmetry; Avon's and Baudin's figures, old style,
# set on the line; a 1 or 2 further off the line than levelling follows set on it)
VERSIONS.update(dict.fromkeys(['Avon', 'Baudin', 'DistinctivePica', 'WideElite', 'Stymie', 'Comet', 'EsteemPica',
                               'PicaVictoria', 'Microtype', 'DistinctiveElite', 'UniversalElite', 'EliteStymieHeavyFace',
                               'EsteemElite', 'EliteVictoria', 'ExtraCondensedEliteGothic'], '1.002'))
VERSIONS.update(GiantPrimerAlternate='1.001', CondensedMicrotype='1.004')
ITALIC = {'Italic': -12.0, 'EliteItalic': -12.0, 'MonzaScript': -10.0, 'OxfordScript': -10.0, 'Baudin': -12.0,
          'Raphael': -12.0}
CAPS_ONLY = S.CAPS_ONLY               # the lower-case keys type the capitals (or there are none)
# Faces not levelled on their lines (common/level.py): the scripts' joined letters have no flat feet or tops
UNLEVELLED = {'MonzaScript', 'OxfordScript'}
# Faces whose lower-case keys type small capitals (or capitals), levelled on their own lines
SMALL_CAPS = S.SMALL_CAPS | CAPS_ONLY
UPM, ADV = 1000, 600
# The AVS faces' unit, 1/40 inch, in font units: their lower case, 4 units, as wide as a 10-pitch cell
AVS_UNIT = 150
SIGMA = 0.6                           # smoothing of the traced ink, in pixels of the scan
MAXSHIFT = 120                        # the largest correction registration may make, in font units
# typographic quotes typed with the typewriter's straight ones
ALIAS = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0xA0: ' '}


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
    # a print at the start of its line where the character has others elsewhere, unless it sits within 4 px
    # of them: a line's first character is typed a little left of the line's cells (by up to 9 px in Elite
    # Gothic Heavy Face, where the carriage had just returned), and with two prints nothing outvotes it
    rest = [o for o in occs if not o.get('first')]
    if rest and len(rest) < len(occs):
        def cx(o):
            ys, xs = np.nonzero(o['ink'] > 0.5); return o['X0'] + xs.mean() - o['x0']
        m = float(np.median([cx(o) for o in rest]))
        occs = [o for o in occs if not o.get('first') or abs(cx(o) - m) <= 4]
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


def average(occs, k, ims=None):
    """the occurrences, placed and registered, averaged as they are (no further alignment)"""
    ims = ims or [place(o, k) for o in occs]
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


# A single print that leans on its page, turned upright (degrees, counterclockwise): by how much more its stem
# leans than its line's others.  Condensed Microtype's P and B lean 0.8 and 1.1 degrees to the right of its
# capitals (themselves 0.5), its j 1.1 to the right of its lower case
TURNED = {'CondensedMicrotype': {'P': 0.8, 'B': 1.1, 'j': 1.1}}


def turned(im, deg):
    """im turned by deg degrees (counterclockwise) about its ink's middle"""
    b = im.bbox(); h, w = im.ink.shape; pad = int(0.02 * max(h, w)) + 2
    ink = np.pad(im.ink, pad)
    c = ((b[0] + b[2]) / 2 - im.x0 + pad, im.top - (b[1] + b[3]) / 2 + pad)
    M = cv2.getRotationMatrix2D(c, deg, 1.0)
    return Img(cv2.warpAffine(ink, M, (ink.shape[1], ink.shape[0]), flags=cv2.INTER_LINEAR), im.x0 - pad,
               im.top + pad)


def unjoined(o, k, ims, counts, line, italic=False):
    """o placed, without its neighbours' ink: where a neighbour touched it, part of the neighbour's ink is in its
    crop (the w's right serif at the x's top left in Stymie, Esteem Pica, Comet; the y's tail under Condensed
    Microtype's x).  Ink outside o's cell (or within 3 px of its edge), where the neighbour has ink in its own
    cell, is dropped: o's own ink beyond its cell, over an empty one or a space, stays"""
    im = place(o, k)
    ink = im.ink.copy()
    xs = im.x0 + np.arange(ink.shape[1])                          # font units from the cell's centre
    for n in line:
        side = n['cell'] - o['cell']
        if abs(side) != 1 or n['ch'] not in ims: continue
        T = ims[n['ch']].shift(side * ADV, 0)
        M = np.float32([[1, 0, T.x0 - im.x0], [0, 1, im.top - T.top]])
        t = cv2.warpAffine(T.ink, M, (ink.shape[1], ink.shape[0]), flags=cv2.INTER_LINEAR) > 0.3
        # (the neighbour's ink in its own cell only: its own reach into o's, from one print, may be o's)
        t &= ((xs < -ADV / 2) if side < 0 else (xs > ADV / 2))[None, :]
        t = cv2.dilate(t.astype(np.uint8), np.ones((int(3 * k) | 1,) * 2, np.uint8)).astype(bool)   # (3 px)
        out = (xs < -ADV / 2 + 3 * k) if side < 0 else (xs > ADV / 2 - 3 * k)
        ink[t & out[None, :]] = 0
        # An upright x's ink further in, in its upper half, on the rows where the neighbour's reaches the shared
        # edge, that its other side doesn't mirror: the rest of the neighbour's stroke (the top of the w's right
        # arm, drooping from Esteem Pica's x's top-left serif).  (Not its lower half: a leaning print's arms
        # don't quite mirror there, and Condensed Microtype's lost a piece of a serif)
        if o['ch'] in SYMMETRIC and not italic:
            edge = (np.abs(xs - side * ADV / 2) < 3 * k)[None, :]
            rows = cv2.dilate((t & edge).any(1).astype(np.uint8)[:, None], np.ones((int(2 * k) | 1, 1), np.uint8))[:, 0] > 0
            r = np.nonzero((ink > 0.5).any(1))[0]
            if len(r): rows[(r[0] + r[-1]) // 2:] = False
            band = (np.abs(xs - side * ADV / 2) < 12 * k)[None, :]
            w = (ink > 0.5).sum(0).astype(float); cx = float((w * xs).sum() / max(w.sum(), 1))   # its middle
            src = np.clip(np.round(2 * cx - xs - im.x0).astype(int), 0, ink.shape[1] - 1)       # mirrored columns
            mirror = ink[:, src] > 0.5
            mirror = cv2.dilate(mirror.astype(np.uint8), np.ones((int(3 * k) | 1,) * 2, np.uint8)).astype(bool)
            ink[rows[:, None] & band & ~mirror] = 0
    return Img(ink, im.x0, im.top)



# letters whose two sides mirror each other (only the x: the capitals touch in the alphabet lines, and their
# serifs aren't always alike)
SYMMETRIC = {'x'}
TAIL = 40                              # (common/level.py's: an edge further than this off its line isn't followed)


def foot(contours):
    """the bottom of a glyph's outline"""
    bp = BoundsPen(None); draw(bp, contours); return bp.bounds[1]


def build(face):
    data = pickle.load(open(os.path.join(BUILD, f'occ-{face}.pkl'), 'rb'))
    p = float(np.median([q for q, _ in data['pitches']])); pitch = data['pitches'][0][1]
    k = ADV / p                                   # font units per scan pixel
    units = None
    if face in S.AVS:                             # proportional: p is the unit, each character its own width
        units = json.load(open(os.path.join(BUILD, f'units-{face}.json')))['units']
        k = AVS_UNIT / p
    def width(ch): return ADV if units is None else units[ch] * AVS_UNIT
    by = {}
    for o in data['occ']:
        by.setdefault(o['ch'], []).append(o)
    glyphs, adv, counts = {}, {}, {}
    ims = {}
    kept = {}
    for ch, occs in by.items():
        occs = register(clean(occs), k); counts[ch] = len(occs); kept[ch] = occs
        ims[ch] = average(occs, k)
    # (then, for a character seen once or twice, its neighbours' ink taken out: nothing outvotes it.  Not in the
    # scripts, whose letters reach into their neighbours' cells by design: Oxford Script's D lost its bowl)
    if units is None and face not in UNLEVELLED:
        lines = {}
        for o in data['occ']: lines.setdefault(o['line'], []).append(o)
        for ch, occs in kept.items():
            if len(occs) >= 3: continue
            placed = [unjoined(o, k, ims, counts, lines[o['line']], face in ITALIC) for o in occs]
            if any(not np.array_equal(a.ink, place(o, k).ink) for a, o in zip(placed, occs)):
                print(f'   {ch}: a neighbour\'s ink taken out')
                ims[ch] = average(occs, k, placed)
    for ch in TURNED.get(face, {}):
        ims[ch] = turned(ims[ch], TURNED[face][ch]); print(f'   {ch}: turned {TURNED[face][ch]:+.1f} degrees')
    for ch, im in ims.items():
        if ch in UNDOTTED and face not in UNLEVELLED and unspecked(im) is not im:
            im = unspecked(im); print(f'   {ch}: a speck removed')
        segs = trace.trace(im.ink, SIGMA * k)
        x0 = im.x0 + width(ch) / 2
        glyphs[gname(ch)] = [[(s[0],) + tuple((q[0] + x0, q[1] + im.top) for q in s[1:]) for s in c] for c in segs]
        adv[gname(ch)] = width(ch)
    if face not in UNLEVELLED:
        moved = level(glyphs, gname, small_caps=face in SMALL_CAPS)
        print('   levelled:', ' '.join(f'{c}{d:+.0f}' for c, d in moved.items() if abs(d) >= 5))
        # A 1 or 2, seen once, can sit further off the line than levelling follows (40 units, for a design's own
        # overhang): Giant Primer Alternate's 1, first in its line, was struck 8 px high, Universal Elite's 1 and 2
        # 4-5 px low.  They stand on the line in lining and old-style figures alike: within 80 units, set on it
        feet = [foot(glyphs[gname(c)]) for c in 'ABDEFHIKLMNPRTXYZ' if glyphs.get(gname(c))]
        base = float(np.median(feet)) if feet else 0.0
        for c in '12':
            n = gname(c)
            if glyphs.get(n) and TAIL < abs(base - foot(glyphs[n])) <= 2 * TAIL:
                dy = base - foot(glyphs[n]); print(f'   {c}: set on the line, {dy:+.0f}')
                glyphs[n] = [[(s[0],) + tuple((q[0], q[1] + dy) for q in s[1:]) for s in cn] for cn in glyphs[n]]
    # (the AVS space: 4 units, as the gaps between the paragraph's words measure)
    glyphs['space'] = []; adv['space'] = ADV if units is None else 4 * AVS_UNIT
    glyphs['.notdef'] = [[('L', (100, 0), (100, 600)), ('L', (100, 600), (500, 600)), ('L', (500, 600), (500, 0)),
                          ('L', (500, 0), (100, 0))]]
    adv['.notdef'] = ADV
    cmap = {ord(ch): gname(ch) for ch in by}
    if face in CAPS_ONLY:
        for c in S.LC: cmap[ord(c)] = gname(c.upper())
    cmap[0x20] = 'space'
    for u, ch in ALIAS.items():
        if ch == ' ' or ch in by: cmap[u] = 'space' if ch == ' ' else gname(ch)
    def top_of(n):
        bp = BoundsPen(None); draw(bp, glyphs[n]); return bp.bounds[3] if bp.bounds else 0
    xh = top_of('x') if 'x' in glyphs and face not in CAPS_ONLY else top_of('X') * 0.7
    cap = top_of('H')
    rare = {c: n for c, n in counts.items() if n < 2}
    print(f'{face}: {len(by)} characters, {"unit" if units else "pitch"} {p:.2f} px; cap height {cap:.0f};'
          f' seen once: {"".join(sorted(rare))}')
    return glyphs, adv, cmap, dict(pitch=pitch, cap=cap, xh=xh, counts=counts,
                                       line=int(round((6000 if units else ADV * pitch) / S.LPI[face])),
                                       proportional=units is not None)


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family = 'Underwood ' + NAMES[face]; style = 'Italic' if face in ITALIC else 'Regular'
    # the full name: the family's own, with the style unless the family already ends in it ("Light Italic")
    full = family if style == 'Regular' or family.endswith(' ' + style) else f'{family} {style}'
    psname = 'Underwood' + face + '-' + style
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
                             'Weight': 'Regular', 'isFixedPitch': not info['proportional']}, cs, {})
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
    # the face's own line spacing, as the catalogue gives it: an inch is 600 units times the pitch (6000 for an
    # AVS face: 40 units of 150)
    line = info['line']
    desc = int(np.floor(lmin)); asc = line + desc
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)

    fb.setupNameTable({
        'familyName': family, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': full,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': 'Traced from the Olivetti Underwood type styles catalogue (about 1970).',
        'description': f'A revival of the Olivetti Underwood typewriter face {NAMES[face]} '
                       f'({"AVS, proportional" if info["proportional"] else str(info["pitch"]) + " pitch"}), '
                       f'traced from its specimens.',
    })
    italic = style == 'Italic'
    from fontTools.ttLib.tables.O_S_2f_2 import Panose
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(info['xh'])), sCapHeight=int(round(info['cap'])), usWeightClass=400,
                achVendID='NONE', fsType=0, fsSelection=(0x01 if italic else 0x40) | 0x80, version=4,
                panose=dict(bFamilyType=2, bSerifStyle=0, bWeight=0, bProportion=3 if info['proportional'] else 9, bContrast=0,
                            bStrokeVariation=0, bArmStyle=0, bLetterForm=0, bMidline=0, bXHeight=0))
    fb.setupPost(isFixedPitch=0 if info['proportional'] else 1, italicAngle=ITALIC.get(face, 0))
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
