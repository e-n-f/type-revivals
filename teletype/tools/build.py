"""Build the Teletype fonts: each character averaged over its prints in the scans, traced, and set in the
machine's fixed cells.  They are of two designs (see README.md): Teletype is Murray, the Model 28 and 35
typebox's, from Kemeny and Kurtz's *BASIC Programming*; Teletype Fresh Ribbon and Teletype Light are the Model
33 typewheel's.

    python3 tools/build.py [Face ...]   ->  fonts/otf/<Face>-Regular.otf, fonts/ttf/<Face>-Regular.ttf

Needs build/occ-<Face>.pkl from tools/read.py.

Every character is 600 font units wide, at 1000 to the em: set at 12 pt, the font prints at the Teletype's own
size, 10 characters to the inch.  A character keeps the place in its cell the prints show on average: x = 0 at
the cell's centre is x = 300 in the font.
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
NAMES = {'Teletype': 'Teletype', 'TeletypeFreshRibbon': 'Teletype Fresh Ribbon', 'TeletypeLight': 'Teletype Light'}
PSNAMES = {'Teletype': 'Teletype', 'TeletypeFreshRibbon': 'TeletypeFreshRibbon', 'TeletypeLight': 'TeletypeLight'}
# Each font's version, in the head table and the name table.  Raise a font's version with every change to
# that font, or font managers treat the new file as a duplicate of the installed one (see CONTRIBUTING.md).
VERSIONS = {'Teletype': '1.002', 'TeletypeFreshRibbon': '1.001', 'TeletypeLight': '1.001'}
# What each font's name table says of it: the design, and the printouts it is traced from
MURRAY = "Murray, the type design of the Teletype Model 28 and 35 typebox"
MODEL33 = "the Teletype Model 33 typewheel's type design"
ABOUT = {
    'Teletype': (MURRAY, "John G. Kemeny and Thomas E. Kurtz's BASIC Programming"),
    'TeletypeFreshRibbon': (MODEL33, "Dr. Dobb's Journal, September 1976, and a 2019 photograph of a Model 33"),
    'TeletypeLight': (MODEL33, "DEC's TSS/8 Time-Sharing System User's Guide (1970)"),
}
ITALIC = set(); SLANT = {}
CAPS_ONLY = S.CAPS_ONLY               # the lower-case codes print the capitals
# Faces not levelled on their lines (common/level.py)
UNLEVELLED = set()
# Faces whose lower-case keys type small capitals (or capitals), levelled on their own lines
SMALL_CAPS = S.SMALL_CAPS | CAPS_ONLY
UPM, ADV = 1000, 600
LPI = 6                               # the Teletype's line feed: 6 lines to the inch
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
TURNED = {}
# Characters taken from some of their prints alone: from one line's (by the line's place in the face's sample),
# or from those of the (line, cell)s given.  Schmale Cursiv's M, from the paragraph's two (its keyboard's lost its
# middle strokes)
ONLY = {'SchmaleCursiv': {'M': {(3, 13), (6, 6)}}}
# Faces whose sample has no hyphen: theirs is the underscore's bar, 0.55 as long, centred on half the x-height
HYPHEN = set()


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


# The newsletters' pages are printed in the other design, the Model 33's: their capitals are shorter and
# wider than the book's (61-65 px by 47-53 at its pitch, where the book's are 69 by 44), and some were printed
# with more ink (PCC's March 1973 issue's strokes are half again as wide).  Averaged in, they make the book's
# characters bolder and squatter, and some of their signs are cut otherwise (their semicolon's tail curls back
# under it).  So a character the book shows more than once is the book's alone, and the newsletters' prints
# serve the others (those it shows fewer than BOOK times): each page's prints thinned or thickened to the book's
# stroke, then scaled to its capitals' height and width.  (Teletype Light's "book" is the TSS/8 guide; its
# "newsletters" HP's code sheets and Interface, in the guide's design, and Bemer's memo, which is in Murray.)
BOOK = 2
# and these characters, whose height differs from one Teletype to another (the TSS/8 guide's prints its period and
# comma higher than HP's code sheets, by a tenth of the capitals' height), are set halfway between the book's
# prints and those of the pages named: their shape is still the book's alone
MIDWAY = {'TeletypeLight': ('.,', 'hp2000-')}
STEMMED = 'EFHILT'

def stroke(occs):
    """the median stroke of the plain-stemmed capitals: ink over the centreline's length"""
    from skimage.morphology import skeletonize
    w = [float(m.sum()) / n for o in occs if o['ch'] in STEMMED
         for m in [o['ink'] > 0.5] for n in [int(skeletonize(m).sum())] if n > 10]
    return float(np.median(w)) if w else None

def extent(occs):
    """the plain-stemmed capitals' median ink height and width"""
    hw = [(ys.max() - ys.min() + 1, xs.max() - xs.min() + 1) for o in occs if o['ch'] in STEMMED
          for m in [o['ink'] > 0.5] for ys in [np.nonzero(m.any(1))[0]] for xs in [np.nonzero(m.any(0))[0]]]
    return tuple(np.median(np.array(hw), 0)) if hw else None

def reweighted(o, d):
    """o's ink with its edge moved in (d > 0) or out by d px, along a signed distance from the edge, so that
    the edge stays smooth"""
    m = (o['ink'] > 0.5).astype(np.uint8)
    pad = int(np.ceil(abs(d))) + 2; mp = np.pad(m, pad)
    sdf = cv2.distanceTransform(mp, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - mp, cv2.DIST_L2, 5)
    ink = np.clip(sdf - d + 0.5, 0, 1).astype(np.float32)
    # (thickened, the image keeps its margin: its corner moves up and left by it in the scan)
    return dict(o, ink=ink[pad:-pad, pad:-pad]) if d > 0 else dict(o, ink=ink, X0=o['X0'] - pad, Y0=o['Y0'] - pad)

def rescaled(o, sx, sy):
    """o's ink scaled about its image's corner, and its measures with it"""
    h, w = o['ink'].shape
    ink = np.clip(cv2.resize(o['ink'], (max(1, round(w * sx)), max(1, round(h * sy))),
                             interpolation=cv2.INTER_CUBIC), 0, 1).astype(np.float32)
    X = lambda v: o['X0'] + (v - o['X0']) * sx; Y = lambda v: o['Y0'] + (v - o['Y0']) * sy
    return dict(o, ink=ink, x0=X(o['x0']), base=Y(o['base']), top=Y(o['top']), bottom=Y(o['bottom']),
                w=o['w'] * sx)

def matched(occs, face):
    pages = getattr(S, 'PAGES', {})
    if not pages: return occs
    book = [o for o in occs if o['scan'] not in pages]
    seen = {}
    for o in book: seen[o['ch']] = seen.get(o['ch'], 0) + 1
    w0 = stroke(book); (h0, x0) = extent(book)
    by = {}
    for o in occs:
        if o['scan'] in pages: by.setdefault(o['scan'], []).append(o)
    out = book
    for scan, os_ in by.items():
        d = (stroke(os_) - w0) / 2
        os_ = [reweighted(o, d) for o in os_] if abs(d) >= 0.25 else os_
        os_ = [o for o in os_ if (o['ink'] > 0.5).sum() >= 4]    # (a fleck thinned away)
        (h, x) = extent(os_); sx, sy = x0 / x, h0 / h
        used = [rescaled(o, sx, sy) for o in os_ if seen.get(o['ch'], 0) < BOOK]
        mid = MIDWAY.get(face, ('', None))
        if mid[1] and scan.startswith(mid[1]):
            used += [dict(rescaled(o, sx, sy), midway=True) for o in os_ if o['ch'] in mid[0] and seen.get(o['ch'], 0) >= BOOK]
        print(f'   {scan}: stroke {"thinned" if d > 0 else "thickened"} {abs(d):.1f} px a side, scaled'
              f' {sx:.2f} x {sy:.2f}; {len(used)} prints used ({"".join(sorted(set(o["ch"] for o in used)))})')
        out = out + used
    return out


def build(face):
    data = pickle.load(open(os.path.join(BUILD, f'occ-{face}.pkl'), 'rb'))
    p = float(np.median([q for q, _ in data['pitches']])); pitch = data['pitches'][0][1]
    k = ADV / p                                   # font units per scan pixel
    units = None
    def width(ch): return ADV
    by = {}
    midway = {}
    for o in matched(data['occ'], face):
        (midway if o.get('midway') else by).setdefault(o['ch'], []).append(o)
    apart = {ch: by.pop(ch) for ch in getattr(S, 'APART', ()) if ch in by}    # (kept out of the font)
    glyphs, adv, counts = {}, {}, {}
    ims = {}
    kept = {}
    for ch, occs in by.items():
        if ch in ONLY.get(face, {}):
            want = ONLY[face][ch]
            occs = [o for o in occs if (o['line'][2] == want if isinstance(want, int) else (o['line'][2], o['cell']) in want)]
        occs = register(clean(occs), k); counts[ch] = len(occs); kept[ch] = occs
        ims[ch] = average(occs, k)
        if ch in midway:
            # each print's foot measured from its own line's baseline (registration moves an average by a few units)
            feet = lambda os_: float(np.median([o['base'] - o['bottom'] for o in os_])) * k
            dy = (feet(midway[ch]) - feet(occs)) / 2
            ims[ch] = Img(ims[ch].ink, ims[ch].x0, ims[ch].top + dy)
            print(f"   {ch}: set halfway to {len(midway[ch])} other prints, {dy:+.0f}")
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
    for face_ in HYPHEN & {face}:
        bp = BoundsPen(None); draw(bp, glyphs['underscore']); x0, y0, x1, y1 = bp.bounds
        bp = BoundsPen(None); draw(bp, glyphs['x']); dy = bp.bounds[3] / 2 - (y0 + y1) / 2
        f = lambda q: ((q[0] - 300) * 0.55 + 300, q[1] + dy)
        glyphs['hyphen'] = [[(s[0],) + tuple(f(q) for q in s[1:]) for s in c] for c in glyphs['underscore']]
        adv['hyphen'] = ADV; by.setdefault('-', []); print('   -: from the underscore')
    # The left arrow: no printout of a face's shows it clearly enough to trace (BASIC Computer Games' Super Star
    # Trek run prints three, 11 px long), but a Model 33 test pattern photographed with its ↑ and ← side by side shows
    # them one shape, the ← the ↑ turned a quarter to the left, as long, its middle at half the capitals' height
    if '↑' in by and '←' not in by:
        bp = BoundsPen(None); draw(bp, glyphs[gname('↑')]); x0, y0, x1, y1 = bp.bounds
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        bp = BoundsPen(None); draw(bp, glyphs[gname('H')]); mid = bp.bounds[3] / 2
        f = lambda q: (ADV / 2 - (q[1] - cy), mid + (q[0] - cx))
        glyphs[gname('←')] = [[(s[0],) + tuple(f(q) for q in s[1:]) for s in c] for c in glyphs[gname('↑')]]
        adv[gname('←')] = ADV; by.setdefault('←', []); print('   ←: the ↑ turned')
    glyphs['space'] = []; adv['space'] = ADV
    glyphs['.notdef'] = [[('L', (100, 0), (100, 600)), ('L', (100, 600), (500, 600)), ('L', (500, 600), (500, 0)),
                          ('L', (500, 0), (100, 0))]]
    adv['.notdef'] = ADV
    cmap = {ord(ch): gname(ch) for ch in by}
    # (the Teletype's up arrow is ASCII-1963's, at the code of ASCII-1967's circumflex)
    # ASCII 1963's arrows, where 1967's put ^ and _
    if '↑' in by: cmap[ord('^')] = gname('↑')
    if '←' in by: cmap[ord('_')] = gname('←')
    if face in CAPS_ONLY:
        for c in S.LC:
            if c.upper() in by: cmap[ord(c)] = gname(c.upper())   # (a capital not yet seen leaves its small letter unmapped too)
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
                                       line=int(round(ADV * pitch / LPI)),
                                       proportional=units is not None)


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family = NAMES[face]; style = 'Italic' if face in ITALIC else 'Regular'
    # the full name: the family's own, with the style unless the family already ends in it ("Light Italic")
    full = family if style == 'Regular' or family.endswith(' ' + style) else f'{family} {style}'
    psname = PSNAMES[face] + '-' + style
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
        'copyright': f'Traced from the Teletype printouts in {ABOUT[face][1]}.',
        'description': f'A revival of {ABOUT[face][0]} (10 characters to the inch), traced from printouts.',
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
