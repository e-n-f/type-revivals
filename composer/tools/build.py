"""Build the Composer fonts: each style's characters averaged over its prints, traced, and set on the Composer's
widths: fonts/otf, fonts/ttf.

    python3 tools/build.py [Face ...]

Every print of a character at the face's own size (build/occ-<Face>.pkl) is scaled to font units, its ink's left
edge at x = 0 and its line's baseline at y = 0; the prints are aligned by phase correlation and averaged, which
cancels most of the printing's and the scan's noise, and the 50 % contour is traced into Bézier curves. Each
glyph is set its fitted left side bearing in from the pen, and advances by its width in whole units
(build/units-<Face>.json).

The em is the face's point size, and a unit its escapement: at 11 point on 1/72 inch, the em is 11 units,
and the font has 1100 units to the em, a Composer unit 100 of them. (On 1/84 inch, 10 point is 11 2/3 units:
1400 to the em, a unit 120.)

A character the face's own size doesn't print (a sign in a specimen whose character set is spoilt) is taken
from the next size down that does, scaled to the face's size.
"""
import os, sys, json, pickle
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, '..', 'common'))
from sources import FACES, INFO, escapement
import trace
from glyphs import average, average_imgs, place
from fontio import draw, autohint
from level import level
from fontTools.agl import UV2AGL
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.reverseContourPen import ReverseContourPen

VERSIONS = {f: '1.001' for f in FACES}        # 1.001: letters and figures levelled (common/level.py)
# units: the word space. The specimens are justified, which only widens it: in their narrowest lines the
# spaces are 2.5 to 3.3 units on average (in Press Roman 2.75, whose space IBM gives as 3 units) in every face
# but Bodoni Book's and Copperplate Gothic's, which are 3.7 to 4
SPACE = {'B': 4, 'CG': 4}
SIGMA = 0.75                # smoothing of the averaged ink, scan pixels (more breaks up the italic's thin strokes)
# characters the font answers for with another's glyph: the Composer's quotes are ‘ and ’
ALIAS = {0x27: '’', 0x60: '‘', 0x2010: '-', 0x2013: '–', 0x2012: '–'}
WEIGHT = {'Light': 300, 'Regular': 400, 'Italic': 400, 'Bold': 700, 'Bold Italic': 700}


def unit(face):
    """font units to a Composer unit, and to the em: the em is size * escapement / 72 units"""
    tf = INFO[face][0]; size = FACES[face][0]; esc = escapement(tf, size)
    u = 100 if size * esc % 72 == 0 else 120
    return u, size * esc * u // 72


# characters printed only once at the face's own size, and that print flawed (Bodoni Book's A lost its left
# hairline in the scan, its L is grey half way up the stem): from another size's prints instead
FROM_SIZE = {('BodoniBook', 'A'): 8, ('BodoniBook', 'L'): 10}


FLAT = set('ABDEFHIKLMNPRTXZ')               # (Copperplate Gothic's are flat too)
FLAT_ROMAN = set('hiklmnrxz')                 # (in the italics they end in curves)
MIXED = {('BodoniBookBold', 'S'), ('JournalRoman', 'z'), ('PressRoman', 'S'), ('PressRomanBold', 'j'),
         ('PressRomanBoldItalic', 'j'), ('UniversLight', '6')}


def clean(os_, k):
    """the prints of a character less those unlike the rest (a misread, a print half lost in the scan): each
    scaled so its darkest ink is black (a faintly printed block), then those whose fit to the first average is
    much below the others' left out, and those with far less ink than the rest"""
    for o in os_:
        p = np.percentile(o['ink'][o['ink'] > 0.1], 95) if (o['ink'] > 0.1).any() else 1
        o['ink'] = np.clip(o['ink'] / max(p, 0.3), 0, 1)
    # a print with much less ink than the fuller prints of the same size: half lost (so faint in the scan
    # that only its darkest strokes were read)
    full = {}
    for o in os_: full.setdefault(o['size'], []).append(float(o['ink'].sum()))
    os_ = [o for o in os_ if o['ink'].sum() >= 0.6 * np.percentile(full[o['size']], 75)]
    # each print's ink centred, up and down, on the prints' median: a line's baseline is fitted from all its
    # letters and can be a few pixels off at a faint line's end, enough to double a hairline in the average
    def mid(o):
        r = np.nonzero((o['ink'] > 0.5).any(1))[0]
        return o['base'] - o['Y0'] - (r[0] + r[-1] + 1) / 2 if len(r) else None
    # (in the face's own size's scale: the prints of other sizes with it are scaled to it)
    m = [mid(o) * o['scale'] for o in os_ if mid(o) is not None]
    os_ = [dict(o, base=o['base'] - (mid(o) - np.median(m) / o['scale'])) if mid(o) is not None else o for o in os_]
    if len(os_) < 4: return os_
    ims = [place(o, k * o['scale']) for o in os_]
    avg = average_imgs(ims)
    def fit(im):
        H, W = avg.ink.shape
        a = np.zeros_like(avg.ink)
        x, y = int(round(im.x0 - avg.x0)), int(round(avg.top - im.top))
        h, w = im.ink.shape
        ys, xs = max(y, 0), max(x, 0); ye, xe = min(y + h, H), min(x + w, W)
        if ye <= ys or xe <= xs: return 0.0
        a[ys:ye, xs:xe] = im.ink[ys - y:ye - y, xs - x:xe - x]
        return float((a * avg.ink).sum() / (np.sqrt((a * a).sum() * (avg.ink ** 2).sum()) + 1e-9))
    f = np.array([fit(im) for im in ims])
    keep = f >= min(np.median(f) - 0.15, 0.85 * np.median(f))
    return [o for o, kp in zip(os_, keep) if kp]



def gname(ch):
    return UV2AGL.get(ord(ch), f'uni{ord(ch):04X}')


def build(face):
    size, slant, _ = FACES[face]
    tf = INFO[face][0]
    UNIT, em = unit(face)
    U = json.load(open(os.path.join(ROOT, 'build', f'units-{face}.json')))
    allocc = [o for o in pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb'))
              if ord(o['char']) < 0xE000]                        # (the unnamed signs: not made)
    slant = next((o.get('slant', slant) for o in allocc if o['size'] == size), slant)
    # a print with much less ink, for its size, than the character's fuller prints at any size: half lost (the
    # scans fade at some lines' starts, where only the darkest strokes were read). Left out, so that a character
    # all of whose prints at the face's own size are so comes from another size
    def area0(o): return float((o['ink'] > 0.3 * o['ink'].max()).sum()) / o['size'] ** 2
    # (a smaller size prints heavier for its size: each size's areas are first put on the face's own size's,
    # by the median ratio of the characters' median areas there and at that size)
    med = {}
    for o in allocc: med.setdefault((o['size'], o['char']), []).append(area0(o))
    med = {key: np.median(v) for key, v in med.items()}
    ratio = {s: np.median([v / med[(size, c)] for (s2, c), v in med.items() if s2 == s and (size, c) in med] or [1])
             for s in set(o['size'] for o in allocc)}
    def area(o): return area0(o) / ratio[o['size']]
    ref = {}
    for o in allocc: ref.setdefault(o['char'], []).append(area(o))
    # (more strictly for letters and figures: a small mark's area is too rough a measure)
    allocc = [o for o in allocc if area(o) >= (0.8 if o['char'].isalnum() else 0.6) * np.percentile(ref[o['char']], 75)]
    # and a letter or figure blurred in the scan (the line starts of some blocks are out of focus): little of
    # its ink full black, where the character's other prints, at any size, have much
    def sharp(o):
        i = o['ink'] / max(float(o['ink'].max()), 1e-6); m = i > 0.15
        return float((i[m] > 0.6).mean()) if m.any() else 0.0
    ref = {}
    for o in allocc: ref.setdefault(o['char'], []).append(sharp(o))
    allocc = [o for o in allocc if not o['char'].isalnum() or sharp(o) >= 0.85 * np.percentile(ref[o['char']], 75)]
    occ = [o for o in allocc if o['size'] == size]
    lost = sorted(set(c for c in ref if any(s == size for s, c2 in med if c2 == c)) - set(o['char'] for o in occ))
    if lost: print(f'{face}: from another size: {"".join(lost)}')
    # another size's prints scaled to the face's own by how much taller its letters print, not by the sizes
    # alone: the smaller sizes are drawn relatively larger (Bodoni Book's 8 point capitals scaled by 12/8 stand
    # a tenth taller than its 12 point's)
    hmed = {}
    for o in allocc:
        if o['char'].isalnum(): hmed.setdefault((o['size'], o['char']), []).append(o['ink'].shape[0] - 8)   # (less the crop's margins)
    hmed = {key: np.median(v) for key, v in hmed.items()}
    hscale = {s: float(np.median([hmed[(size, c)] / v for (s2, c), v in hmed.items() if s2 == s and (size, c) in hmed]
                                 or [size / s])) for s in set(o['size'] for o in allocc)}
    px = U['dpi'] / U['escapement']             # scan pixels to a unit
    k = UNIT / px                               # font units to a scan pixel
    by = {}
    for o in occ: by.setdefault(o['char'], []).append(o)
    for o in sorted(allocc, key=lambda o: -o['size']):          # a character missing: from the largest other size
        if o['char'] not in by or by[o['char']][0]['size'] == o['size'] != size:
            by.setdefault(o['char'], []).append(o)
    glyphs, adv = {}, {}
    for ch, os_ in by.items():
        if (face, ch) in FROM_SIZE:
            os_ = [o for o in allocc if o['char'] == ch and o['size'] == FROM_SIZE[(face, ch)]]
        # a character printed once at its size, and that print flawed (a nick, a blot, a broken stroke): the
        # other sizes' prints of it averaged in, each scaled to it. (Not for every such character: the sizes
        # are drawn a little differently, and a hairline they don't share is lost)
        own = [dict(o, scale=hscale[o['size']]) for o in os_]
        more = [dict(o, scale=hscale[o['size']]) for o in allocc
                if (face, ch) in MIXED and o['char'] == ch and o['size'] != os_[0]['size'] and o['size'] >= 8]
        im = average_imgs([place(o, k * o['scale']) for o in clean(own + more, k)])
        # a letter that stands flat on the baseline set on it: a line's baseline is fitted through its letters'
        # bottoms, but can be a pixel or two out at a line's end (Journal Roman Italic's XYZ stood low)
        if ch in FLAT or (ch in FLAT_ROMAN and 'Italic' not in INFO[face][2]):
            rows = np.nonzero((im.ink > 0.5).any(1))[0]
            bottom = im.top - (rows[-1] + 1)
            if abs(bottom) < 0.04 * em: im = im.shift(0, -bottom)
        im = im.shift(U['left'][ch] * UNIT, 0)          # the ink's left edge its side bearing in from the pen
        segs = trace.trace(im.ink, SIGMA * k)
        glyphs[gname(ch)] = [[(s[0],) + tuple((p[0] + im.x0, p[1] + im.top) for p in s[1:]) for s in c] for c in segs]
        adv[gname(ch)] = U['widths'][ch] * UNIT
    # each letter and figure levelled on its line (common/level.py): Pyramid Italic's U stood 17 units over its
    # capitals and its W 25 under; and the U, round at its foot, had been stood on the baseline like a flat one
    italic = 'Italic' in INFO[face][2]
    moved = level(glyphs, gname, em=float(em), curved='hiklmnrxz' if italic else '')
    print('   levelled:', ' '.join(f'{c}{d:+.0f}' for c, d in moved.items() if abs(d) >= 6))
    glyphs['space'] = []; adv['space'] = SPACE.get(tf, 3) * UNIT
    glyphs['.notdef'] = [[('L', (60, 0), (60, 700)), ('L', (60, 700), (440, 700)), ('L', (440, 700), (440, 0)),
                          ('L', (440, 0), (60, 0))]]
    adv['.notdef'] = 500
    cmap = {ord(ch): gname(ch) for ch in by}
    cmap[0x20] = 'space'; cmap[0xA0] = 'space'
    for u, ch in ALIAS.items():
        if u not in cmap and ch in by: cmap[u] = gname(ch)
    if tf == 'CG':          # capitals only: the lower case answers with them
        for ch in 'abcdefghijklmnopqrstuvwxyz':
            if ch.upper() in by: cmap[ord(ch)] = gname(ch.upper())
    print(f'{face}: {len(by)} characters, from {len(occ)} prints')
    return glyphs, adv, cmap, dict(em=em, slant=slant)


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family, style = 'Composer ' + INFO[face][1], INFO[face][2]
    psname = family.replace(' ', '') + '-' + style.replace(' ', '')
    # a Light is a family of its own to applications that know only Regular, Italic, Bold and Bold Italic
    rfamily, rstyle = (f'{family} Light', 'Regular') if style == 'Light' else (family, style)
    VERSION = VERSIONS[face]
    order = ['.notdef', 'space'] + sorted(n for n in glyphs if n not in ('.notdef', 'space'))
    fb = FontBuilder(info['em'], isTTF=not otf)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    bold, italic = 'Bold' in style, 'Italic' in style
    if otf:
        cs = {}
        for n in order:
            pen = T2CharStringPen(adv[n], None); draw(ReverseContourPen(pen), glyphs[n]); cs[n] = pen.getCharString()
        fb.setupCFF(psname, {'FullName': f'{family} {style}', 'FamilyName': family,
                             'Weight': style.replace(' Italic', '').replace('Italic', 'Regular')}, cs, {})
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
    # lines an em apart (set solid), the letters' descenders below the baseline and the rest above
    desc = int(np.floor(lmin)); asc = info['em'] + desc
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
    names = {} if rfamily == family else {'typographicFamily': family, 'typographicSubfamily': style}
    fb.setupNameTable({
        **names,
        'familyName': rfamily, 'styleName': rstyle,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': f'{family} {style}' if style != 'Regular' else family,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': 'Traced from IBM\'s Selectric Composer Type Style Portfolio.',
        'description': f'A revival of the IBM Selectric Composer\'s {family[9:]} {style}, traced from the specimens '
                       f'of IBM\'s Selectric Composer Type Style Portfolio, '
                       f'on the Composer\'s unit widths.',
    })
    def top(n):
        n = n if n in glyphs else n.upper()             # (Copperplate Gothic: no x)
        bp = BoundsPen(None); draw(bp, glyphs[n]); return bp.bounds[3]
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(top('x'))), sCapHeight=int(round(top('H'))),
                usWeightClass=WEIGHT[style], achVendID='NONE', fsType=0,
                fsSelection=(0x20 if bold else 0) | (0x01 if italic else 0) | (0x40 if not (bold or italic) else 0) | 0x80,
                version=4)
    fb.setupPost(italicAngle=-float(np.degrees(np.arctan(info['slant']))) if italic else 0)
    fb.font['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    fb.font['head'].fontRevision = float(VERSION)
    d = os.path.join(ROOT, 'fonts', 'otf' if otf else 'ttf')
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f'{psname}.{"otf" if otf else "ttf"}')
    fb.save(p)
    if not otf: autohint(p)
    print('  wrote', os.path.relpath(p, ROOT), len(order), 'glyphs')


if __name__ == '__main__':
    for face in [a for a in sys.argv[1:] if a in VERSIONS] or list(VERSIONS):
        data = build(face)
        font(face, True, data); font(face, False, data)
