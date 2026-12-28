"""Build the Composer fonts: each style's characters averaged over its prints, traced, and set on the Composer's
widths: fonts/otf, fonts/ttf.

    python3 tools/build.py [Face ...]

Every print of a character at the face's own size (build/occ-<Face>.pkl) is scaled to font units, its ink's left
edge at x = 0 and its line's baseline at y = 0; the prints are aligned by phase correlation and averaged, which
cancels most of the printing's and the scan's noise, and the 50 % contour is traced into Bézier curves. Each
glyph is set its fitted left side bearing in from the pen, and advances by its width in whole units
(build/units-<Face>.json).

The em is the face's point size and a unit its escapement: at 11 point, 1/72 inch, so the em is 11 units. The
fonts have 1100 units to the em, a Composer unit 100 of them.
"""
import os, sys, json, pickle
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, '..', 'common'))
from sources import FACES
import trace
from glyphs import average
from fontio import draw, autohint
from fontTools.agl import UV2AGL
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.reverseContourPen import ReverseContourPen

UNIT = 100                  # font units to a Composer unit
VERSIONS = {'PressRoman': '1.000', 'PressRomanItalic': '1.000', 'PressRomanBold': '1.000',
            'PressRomanBoldItalic': '1.000'}
FAMILY = {f: 'Composer Press Roman' for f in VERSIONS}
STYLE = {'PressRoman': 'Regular', 'PressRomanItalic': 'Italic', 'PressRomanBold': 'Bold',
         'PressRomanBoldItalic': 'Bold Italic'}
SPACE = 3                   # units: the word space (justified, the specimens' spaces run from 2.75 to 4.1)
SIGMA = 0.75                # smoothing of the averaged ink, scan pixels (more breaks up the italic's thin strokes)
# characters the font answers for with another's glyph: the Composer's quotes are ‘ and ’
ALIAS = {0x27: '’', 0x60: '‘', 0x2010: '-', 0x2013: '–'}


def gname(ch):
    return UV2AGL.get(ord(ch), f'uni{ord(ch):04X}')


def build(face):
    size, slant, _ = FACES[face]
    U = json.load(open(os.path.join(ROOT, 'build', f'units-{face}.json')))
    occ = [o for o in pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb')) if o['size'] == size]
    px = U['dpi'] / U['escapement']             # scan pixels to a unit
    k = UNIT / px                               # font units to a scan pixel
    by = {}
    for o in occ: by.setdefault(o['char'], []).append(o)
    glyphs, adv = {}, {}
    for ch, os_ in by.items():
        im = average(os_, k)
        im = im.shift(U['left'][ch] * UNIT, 0)          # the ink's left edge its side bearing in from the pen
        segs = trace.trace(im.ink, SIGMA * k)
        glyphs[gname(ch)] = [[(s[0],) + tuple((p[0] + im.x0, p[1] + im.top) for p in s[1:]) for s in c] for c in segs]
        adv[gname(ch)] = U['widths'][ch] * UNIT
    glyphs['space'] = []; adv['space'] = SPACE * UNIT
    glyphs['.notdef'] = [[('L', (60, 0), (60, 700)), ('L', (60, 700), (440, 700)), ('L', (440, 700), (440, 0)),
                          ('L', (440, 0), (60, 0))]]
    adv['.notdef'] = 500
    cmap = {ord(ch): gname(ch) for ch in by}
    cmap[0x20] = 'space'; cmap[0xA0] = 'space'
    for u, ch in ALIAS.items():
        if u not in cmap and ch in by: cmap[u] = gname(ch)
    print(f'{face}: {len(by)} characters, from {len(occ)} prints')
    return glyphs, adv, cmap, dict(em=size * UNIT, slant=slant)


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family, style = FAMILY[face], STYLE[face]
    psname = family.replace(' ', '') + '-' + style.replace(' ', '')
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
                             'Weight': 'Bold' if bold else 'Regular'}, cs, {})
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
    fb.setupNameTable({
        'familyName': family, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': f'{family} {style}' if style != 'Regular' else family,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': 'Traced from IBM\'s Selectric Composer Type Style Portfolio.',
        'description': f'A revival of the IBM Selectric Composer\'s {family[9:]} {style}, traced from its specimens, '
                       f'on the Composer\'s unit widths.',
    })
    xh = lambda n: BoundsPen(None)
    def top(n):
        bp = BoundsPen(None); draw(bp, glyphs[n]); return bp.bounds[3]
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(top('x'))), sCapHeight=int(round(top('H'))),
                usWeightClass=700 if bold else 400, achVendID='NONE', fsType=0,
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
