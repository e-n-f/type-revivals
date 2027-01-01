"""Build the Smith-Corona fonts: each Smith-Corona office typewriter face's characters averaged over its page of
the book, traced, and set in the typewriter's fixed cells.

    python3 tools/build.py [Pica Elite ...]   ->  fonts/otf/SmithCorona<Face>-Regular.otf, fonts/ttf/...ttf

Needs build/occ-*.pkl from tools/read.py.

Every character is 600 font units wide, at 1000 to the em: a face of t characters to the inch set at 120 / t pt
(pica, 10 to the inch, at 12 pt; elite, 12, at 10 pt) prints at the typewriter's own size.  A character keeps
the place in its cell the scan shows: x = 0 at the cell's centre on the scan is x = 300 in the font.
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
# the book's names, from the faces' keys; with their style numbers
NAMES = {f: re.sub(r'(?<=[a-z])(?=[A-Z0-9])', ' ', f) for f in S.FACES}
NAMES.update(Book='Book Type', Print='Print Type', Empire='Empire Type')
NUMBERS = dict(Pica=1, PicaItalic=2, MediumRoman=3, PicaGothic=4, Elite=66, LargeGothic=7, LargePica=8,
               LargeItalic=10, Book=14, LargeBook=15, EliteGothic=16, LargeBulletin=17, OldEnglish=18,
               Print=21, Bulletin=22, Micro=23, MultigraphElite=24, MultigraphPica=25, RadioGothic=26,
               CaslonBulletin=27, MicroGothic=28, BulletinGothic=29, SightSaver=30, UltraMicroElite=31,
               MediumRomanScript=32, UltraMicroGothic=33, LargeElite=44, Script=46, SightEase=47,
               PicaPride=58, ElitePride=59, Empire=65, BasicWriting=67, SecretariatElite=75,
               # (the later guide's: its No. 75 is another face than the book's)
               ArtisticCalligraphic=75, PresidentialElite=77, PresidentialPica=78, RegencyPica=80, TempoElite=83,
               ClassicPica=85, ClassicElite=86, JudicialPica=87, CorporateOblique=91, TempoPica=93,
               MacrotypeGothic=94, EmpireElite=95)
NUMBERS = {f: n for f, n in NUMBERS.items() if f in S.FACES}
LABELS = dict(LargeElite='44A')          # (the book's number, where it isn't just the number)
# (the PostScript names, in ASCII)
PSNAMES = {f: f for f in S.FACES}
# Where each face was traced from
GUIDE = {f for f in S.FACES if S.FACES[f][0][0].startswith('smith-corona-guide')}
SOURCE = {f: 'Traced from Smith-Corona\'s "Type Styles Selection Guide" (SCM Corporation).' if f in GUIDE else
             'Traced from Smith-Corona\'s book "Type Styles and Keyboards for Smith-Corona Office Typewriters" (1954).'
          for f in S.FACES}
# Each font's version, in the head table and the name table.  Raise a font's version with every change to
# that font, or font managers treat the new file as a duplicate of the installed one (see CONTRIBUTING.md).
# (in the README's order: by the faces' numbers)
VERSIONS = {f: '1.000' for f in sorted(S.FACES, key=lambda f: NUMBERS[f])}
VERSIONS.update(UltraMicroElite='1.001', Book='1.001')       # (their W's left serif, no longer cut off)
# The italics, and their slant
ITALIC = {'PicaItalic', 'LargeItalic', 'CorporateOblique'}
# (measured on their l, I, d and h stems: the italics about 12 degrees, Corporate Oblique 14, the script 20)
SLANT = {'PicaItalic': -12.0, 'LargeItalic': -12.0, 'CorporateOblique': -14.0, 'ArtisticCalligraphic': -20.0}
CAPS_ONLY = S.CAPS_ONLY               # the lower-case keys type the capitals (or there are none)
# Faces not levelled on their lines (common/level.py)
UNLEVELLED = set()
# Faces whose lower-case keys type small capitals (or capitals), levelled on their own lines
SMALL_CAPS = S.SMALL_CAPS | CAPS_ONLY
# The book's line spacing: 9 lines to the inch for the micro types, 3 for the 5-pitch bulletins (whose capitals
# are taller than a sixth of an inch), 6 for the others (the larger types' pages say 3, double spaced)
LPI = {f: 9 if 'Micro' in f else 3 if S.FACES[f][0][2] == 5 else 6 for f in S.FACES}
LPI.update(ArtisticCalligraphic=4, MacrotypeGothic=4)          # (the later guide's: 4 lines to the inch)
UPM, ADV = 1000, 600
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
    # (and any piece wholly above the largest, clear of it: a letter or digit has none.  Print's 6, under the
    # underscore's key, carries a bar of that underscore's from the line above)
    gap = 0.05 * (main[3] - main[1])
    keep = [q for q in ps[1:] if not (((q.ink > 1 / 3).sum() < total / 20 or q.ink.max() <= 0.6)
                                      and (q.bbox(1 / 3)[1] >= main[3] or q.bbox(1 / 3)[3] <= main[1]))
                                  and not q.bbox(1 / 3)[1] >= main[3] + gap]
    if len(keep) == len(ps) - 1: return im
    ink = ps[0].ink.copy()
    for q in keep: ink = np.maximum(ink, q.ink)
    return Img(ink, im.x0, im.top)


# A single print that leans on its page, turned upright (degrees, counterclockwise): by how much more its stem
# leans than its line's others
TURNED = {}
# Characters taken from some of their prints alone: from one line's (by the line's place in the face's sample),
# or from those of the (line, cell)s given, or from one of the face's pages alone (('page', its place in the
# face's list)).  Ultra Micro Elite's signs, crowded into their 16-pitch cells on its first page, from its second
# Large Gothic's small z, from its alphabet's alone: its two prints (the other in the paragraph's "SIZE") don't
# register, and their average loses the diagonal
# Multigraph Pica's 5 likewise from its figures line's: its other print, the heading's "No. 25", is taller
ONLY = {'UltraMicroElite': {c: ('page', 1) for c in '"#$%&*+:@'}, 'LargeGothic': {'z': 19}, 'MultigraphPica': {'5': 19}}
# Faces whose sample has no hyphen: theirs is the underscore's bar, 0.55 as long, centred on half the x-height
HYPHEN = set()
# Faces whose keyboard has an underscore that the page's signs line loses to the line below it: theirs is the
# hyphen's bar, lengthened across the cell (-30 to 630) with its top at -120, where the other faces' sit
UNDERSCORE = {'Elite', 'MediumRoman', 'Print', 'SightEase', 'SightSaver', 'ArtisticCalligraphic'}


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



# Capitals whose outer serifs reach past their cells and over their neighbours' (Ultra Micro Elite's and Book
# Type's W, over the alphabet's V): kept whole, as printed, since taking the neighbours' ink out would cut them off
OVERHANG = {'UltraMicroElite': 'W', 'Book': 'W'}

# letters whose two sides mirror each other (only the x: the capitals touch in the alphabet lines, and their
# serifs aren't always alike)
SYMMETRIC = {'x'}
TAIL = 40                              # (common/level.py's: an edge further than this off its line isn't followed)


def foot(contours):
    """the bottom of a glyph's outline"""
    bp = BoundsPen(None); draw(bp, contours); return bp.bounds[1]


def build(face):
    data = pickle.load(open(os.path.join(BUILD, f'occ-{face}.pkl'), 'rb'))
    # (the face's own pitch: its first page's; a second page typed at a wider spacing is read at the same size)
    p = float(data['pitches'][0][0]); pitch = data['pitches'][0][1]
    k = ADV / p                                   # font units per scan pixel
    units = None
    def width(ch): return ADV
    by = {}
    for o in data['occ']:
        by.setdefault(o['ch'], []).append(o)
    glyphs, adv, counts = {}, {}, {}
    ims = {}
    kept = {}
    for ch, occs in by.items():
        if ch in ONLY.get(face, {}):
            want = ONLY[face][ch]
            if isinstance(want, tuple) and want[0] == 'page':
                page = S.FACES[face][want[1]]
                occs = [o for o in occs if o['line'][:2] == (page[0], page[1])]
            else:
                occs = [o for o in occs if (o['line'][2] == want if isinstance(want, int) else (o['line'][2], o['cell']) in want)]
        occs = register(clean(occs), k); counts[ch] = len(occs); kept[ch] = occs
        ims[ch] = average(occs, k)
    # (then, for a character seen once or twice, its neighbours' ink taken out: nothing outvotes it.  Not in the
    # scripts, whose letters reach into their neighbours' cells by design: Oxford Script's D lost its bowl)
    if units is None and face not in UNLEVELLED:
        lines = {}
        for o in data['occ']: lines.setdefault(o['line'], []).append(o)
        for ch, occs in kept.items():
            if len(occs) >= 3 or ch in OVERHANG.get(face, ''): continue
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
    for face_ in HYPHEN & {face}:
        bp = BoundsPen(None); draw(bp, glyphs['underscore']); x0, y0, x1, y1 = bp.bounds
        bp = BoundsPen(None); draw(bp, glyphs['x']); dy = bp.bounds[3] / 2 - (y0 + y1) / 2
        f = lambda q: ((q[0] - 300) * 0.55 + 300, q[1] + dy)
        glyphs['hyphen'] = [[(s[0],) + tuple(f(q) for q in s[1:]) for s in c] for c in glyphs['underscore']]
        adv['hyphen'] = ADV; by.setdefault('-', []); print('   -: from the underscore')
    if face in UNDERSCORE and '_' not in by:
        bp = BoundsPen(None); draw(bp, glyphs['hyphen']); x0, y0, x1, y1 = bp.bounds
        f = lambda q: (-30 + (q[0] - x0) * 660 / (x1 - x0), q[1] - y1 - 120)
        glyphs['underscore'] = [[(s[0],) + tuple(f(q) for q in s[1:]) for s in c] for c in glyphs['hyphen']]
        adv['underscore'] = ADV; by.setdefault('_', []); print('   _: from the hyphen')
    glyphs['space'] = []; adv['space'] = ADV
    glyphs['.notdef'] = [[('L', (100, 0), (100, 600)), ('L', (100, 600), (500, 600)), ('L', (500, 600), (500, 0)),
                          ('L', (500, 0), (100, 0))]]
    adv['.notdef'] = ADV
    cmap = {ord(ch): gname(ch) for ch in by}
    # (no 1 on the keyboards No. 20A and 217: the typists' l)
    if '1' not in by and 'l' in by: cmap[ord('1')] = gname('l')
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
                                       line=int(round(ADV * pitch / LPI[face])),
                                       proportional=units is not None)


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family = 'Smith-Corona ' + NAMES[face]; style = 'Italic' if face in ITALIC else 'Regular'
    # the full name: the family's own, with the style unless the family already ends in it ("Light Italic")
    full = family if style == 'Regular' or family.endswith(' ' + style) else f'{family} {style}'
    psname = 'SmithCorona' + PSNAMES[face] + '-' + style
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
    # single spacing, 6 lines to the inch: an inch is 600 units times the pitch
    line = info['line']
    desc = int(np.floor(lmin)); asc = line + desc
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)

    fb.setupNameTable({
        'familyName': family, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': full,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': SOURCE[face],
        'description': f'A revival of the Smith-Corona office typewriter type style No. '
                       f'{LABELS.get(face, NUMBERS[face])}, {NAMES[face]} ({info["pitch"]:g} to the inch), traced from '
                       f'its specimen{"" if face in GUIDE else " page"}.',
    })
    italic = style == 'Italic'
    from fontTools.ttLib.tables.O_S_2f_2 import Panose
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(info['xh'])), sCapHeight=int(round(info['cap'])), usWeightClass=400,
                achVendID='NONE', fsType=0, fsSelection=(0x01 if italic else 0x40) | 0x80, version=4,
                panose=dict(bFamilyType=2, bSerifStyle=0, bWeight=0, bProportion=3 if info['proportional'] else 9, bContrast=0,
                            bStrokeVariation=0, bArmStyle=0, bLetterForm=0, bMidline=0, bXHeight=0))
    fb.setupPost(isFixedPitch=0 if info['proportional'] else 1, italicAngle=SLANT.get(face, 0))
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
