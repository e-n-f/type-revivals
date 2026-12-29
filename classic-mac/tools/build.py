"""Build the classic Mac recreations: each character traced from an upscaled sheet of the bitmap font, on the
bitmap's own metrics.

    python3 tools/build.py [athens]

For each font, scans/<font>-upscaled.png is the bitmap font's glyph sheet upscaled to 36 times its pixels, and
scans/<font>-glyphs.json says where each character is on it: the cell it occupies, its origin (pen position on the
baseline) and the bitmap's advance width, in the coordinates of the sheet at 6 times (so the upscaled sheet's are
6 times those). Each character's ink is cut from its cell, traced at its 50 % contour, and placed by its origin.
One bitmap pixel is 50 font units, so every advance, the ascender and the descender are exactly the bitmap's, and
the em is the bitmap's point size in pixels (900 units for Athens 18).
The bitmap font itself (scans/<Font>_<size>.dfont, tools/bitmap.py) gives the space and the vertical metrics.
"""
import os, sys, json
import numpy as np, cv2
from PIL import Image
from fontTools.agl import UV2AGL
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.reverseContourPen import ReverseContourPen

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, '..', 'common'))
import trace
from fontio import draw, autohint
import bitmap

Image.MAX_IMAGE_PIXELS = None

PX = 50                                   # font units per bitmap pixel
VERSIONS = {'athens': '1.004', 'chicago': '1.004', 'geneva': '1.003', 'monaco': '1.005', 'london': '1.000',
            'boston': '1.000', 'toronto': '1.000', 'newyork12': '1.006', 'newyork18': '1.000'}
# the size the Mac's menus gave the bitmap font, in points: its em, at 72 dpi, in pixels (the strike's 22 px are
# its ascender and descender), so that set at 18 pt Athens HD matches Athens 18
SIZE = {'athens': 18, 'chicago': 12, 'geneva': 12, 'monaco': 12, 'london': 18, 'boston': 20,
        'toronto': 12, 'newyork12': 12, 'newyork18': 18}
NAMES = {'athens': 'Athens HD', 'chicago': 'Chicago HD', 'geneva': 'Geneva HD', 'monaco': 'Monaco HD',
         'london': 'London HD', 'boston': 'Boston HD', 'toronto': 'Toronto HD',
         'newyork12': 'New York 12 HD', 'newyork18': 'New York 18 HD'}
ORIGINAL = {'athens': ('Athens', 'Susan Kare', 1984), 'chicago': ('Chicago', 'Susan Kare', 1984),
            'geneva': ('Geneva', 'Susan Kare', 1984), 'monaco': ('Monaco', 'Susan Kare', 1984),
            'london': ('London', 'Susan Kare', 1984), 'boston': ('Boston', 'Charles Maurer', '1984–1985'),
            'toronto': ('Toronto', 'Susan Kare', 1984), 'newyork12': ('New York', 'Susan Kare', 1984),
            'newyork18': ('New York', 'Susan Kare', 1984)}
# Characters the sheet names by their Mac control codes, at their Unicode places: Chicago's command key, check
# mark, diamond and Apple logo (the logo where Apple's own fonts put it, in the Private Use Area). The OS X
# .dfont keeps them at Mac OS Roman 0xD9-0xDC instead, in the places of Ÿ ⁄ ¤ ‹.
CODES = {'chicago': {'<11>': 0x2318, '<12>': 0x2713, '<13>': 0x25C6, '<14>': 0xF8FF},
# Boston (from an Icelandic system disk) isn't Mac OS Roman above 0x7F, though its .dfont and the sheet name its
# characters as if it were: Mac OS Icelandic's Ý Ð ð Þ þ ý, and in places of its own Greek letters, music signs,
# arrows, fractions, × ≃ ≡. Each is at its own Unicode place (the sheet's name for it, Mac OS Roman's, first)
         'boston': {'†': 0xDD, '‹': 0xD0, '›': 0xF0, 'ﬁ': 0xDE, 'ﬂ': 0xFE, '‡': 0xFD,
                    '®': 0x3A6, '∂': 0x3B4, '∫': 0x3B2, '¬': 0x3C8, 'ƒ': 0x3C6, '„': 0x39E, '‰': 0x3B5,
                    'Ê': 0x3C4, 'Ë': 0x398, 'È': 0x3A8, 'Î': 0x3C9, 'Ï': 0x3B1, 'Ì': 0x3B3, 'Ô': 0x393,
                    'Ò': 0x3BB, 'Û': 0x3B6, 'Ù': 0x3C7, 'ı': 0x3C5, 'ˆ': 0x3A5, '˜': 0x3BD, '˙': 0x3B7,
                    '˚': 0x3B9, 'ª': 0x266D, 'º': 0x266F, '¯': 0x266E, '·': 0x2192, '‚': 0x2190, '⁄': 0x21C6,
                    'À': 0x2153, 'Ã': 0xBE, 'Â': 0xBC, '◊': 0xD7, 'Ÿ': 0x2243, '˘': 0x2261}}
MOVED = {'chicago': 'Ÿ⁄¤‹'}
# further code points for a character: Ω is both the Greek letter and the ohm sign (Mac OS Roman 0xBD is either)
ALSO = {'Ω': [0x2126]}
# and in one font only: Boston's Mac OS Roman ∑ ∏ ∆ µ, among its Greek letters, are Σ Π Δ μ too
ALSO_IN = {'boston': {'∑': [0x3A3], '∏': [0x3A0], '∆': [0x394], 'µ': [0x3BC]}}
SIGMA = 1.5                               # smoothing of the traced ink, in font units
# Font units taken off each side of every stroke (a negative number: added). Traced at their 50 % contour, the
# glyphs come out with a little less ink than their bitmaps (the pixels' corners rounded, the steps of diagonals
# cut); each font is thickened by as much as gives it its bitmap's ink, over A-Z, a-z and 0-9 (tools/weight.py)
LIGHTEN = {'athens': -1, 'chicago': -1, 'geneva': -2, 'monaco': -3, 'london': -5, 'boston': 1,
           'toronto': -2, 'newyork12': -2, 'newyork18': -1}
# Accented letters whose accent the upscaling got wrong: Geneva 12's acute, grave and dieresis are two or three
# pixels, and on the sheet á à é came out as circumflexes, ä and ï as broken marks. Each takes the accent of a
# letter the sheet gets right whose bitmap accent has the same pixels (reaccent())
REACCENT = {'geneva': 'áàäéï', 'monaco': 'àë'}          # Monaco's à came out a circumflex, its ë's dots an arch
# Monospaced fonts: every advance, in bitmap pixels. Monaco 12's © and ® advance only 6 in the bitmap (the left of
# each circle is cut off); here they advance 7 like the rest, their ink where the bitmap has it, and the font is
# marked fixed-pitch
MONO = {'monaco': 7}
# Sheets whose upscaling textured the strokes (Boston's diagonals are hatched, lighter in flecks by their edges):
# dents and holes narrower than this many font units a side are filled before tracing, or they come out chips
CLOSE = {'boston': 4}
# Letters the upscaling drew too large: New York 12's a (and so its accented a's and æ) came out reaching from 7 to
# 343 font units, where c, e and o reach from 20 to 333 and the flat-topped x from 12 to 339; its bitmap is 7
# pixels high, as theirs are. Its body is squeezed from the one span (font units, as traced) to the other, and an
# accent over it moved down with it
SQUEEZE = {'newyork12': ('aàáâãäåæ', (7, 343), (11, 333))}
# Glyphs the upscaling drew thinner than the rest, thickened this many more font units a side: New York 12's J,
# whose stem came out 4 units thinner than I's, though both are a pixel wide in the bitmap
THICKER = {'newyork12': {'J': 2}}
# The fonts' descriptions (the name table's), where not a classic Mac font's
DESCRIPTION = {}


def gname(ch):
    return UV2AGL.get(ord(ch), f'uni{ord(ch):04X}')


def glyphs(font):
    """{char: (contours in font units, advance)} traced from the upscaled sheet"""
    info = json.load(open(os.path.join(ROOT, 'scans', f'{font}-glyphs.json')))
    def load(name):
        sheet = np.asarray(Image.open(os.path.join(ROOT, 'scans', name)).convert('L'), np.float32) / 255
        k = sheet.shape[1] / info['image_size'][0]           # sheet pixels per layout pixel
        return sheet, k, float(np.median(sheet)), float(np.percentile(sheet, 0.5))
    sheet, k, paper, dark = load(f'{font}-upscaled.png')
    out = {}
    # each glyph's room across: two bitmap pixels past its ink box, but not past halfway to its neighbours' on the
    # same line. Glyphs that touch on the sheet are one piece of ink, divided
    # there; a glyph pasted in from another source, reaching a little past its box, keeps what it reaches
    ink_box = lambda g: (min(g['ink_best'][0], g['ink_avg'][0]), max(g['ink_best'][2], g['ink_avg'][2]))
    room = {}
    by_line = {}
    for g in info['glyphs']: by_line.setdefault(g['line'], []).append(g)
    for gs in by_line.values():
        gs = sorted(gs, key=lambda g: ink_box(g)[0])
        for i, g in enumerate(gs):
            a, b = ink_box(g); p = 2 * info['scale'][0]
            lo, hi = a - p, b + p
            if i > 0: lo = max(lo, (ink_box(gs[i - 1])[1] + a) / 2)
            if i < len(gs) - 1: hi = min(hi, (b + ink_box(gs[i + 1])[0]) / 2)
            room[g['char']] = (lo, hi)
    for g in info['glyphs']:
        f = PX / (info['scale'][0] * k)                      # font units per sheet pixel
        pad = int(round(2 * info['scale'][0] * k))         # two bitmap pixels
        # the cell and two pixels round it: a glyph pasted in from another source can reach a little past its
        # cell. Its pieces of ink are those mostly inside the cell (a neighbour's can reach into it too)
        cx0, cy0, cx1, cy1 = (int(round(v * k)) for v in g['cell'])
        x0, y0 = max(0, cx0 - pad), max(0, cy0 - pad)
        x1, y1 = min(sheet.shape[1], cx1 + pad), min(sheet.shape[0], cy1 + pad)
        crop = np.clip((paper - sheet[y0:y1, x0:x1]) / max(paper - dark, 0.2), 0, 1)
        lo, hi = (v * k for v in room[g['char']])
        cols = np.arange(x0, x1)
        crop[:, (cols < lo) | (cols >= hi)] = 0
        n, lab, st, _ = cv2.connectedComponentsWithStats((crop > 0.25).astype(np.uint8), 8)
        inside = np.bincount(lab[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0].ravel(), minlength=n)
        own = [i for i in range(1, n) if inside[i] > 0.5 * st[i][4]]
        crop = np.where(np.isin(lab, own), crop, 0).astype(np.float32)
        ink = cv2.resize(crop, (int(round(crop.shape[1] * f)), int(round(crop.shape[0] * f))),
                         interpolation=cv2.INTER_LINEAR)
        if font in CLOSE:
            disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * CLOSE[font] + 1,) * 2)
            ink = cv2.erode(cv2.dilate(ink, disc), disc)
        r = LIGHTEN.get(font, 0)
        if r: r -= THICKER.get(font, {}).get(g['char'], 0)
        if r:
            disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * abs(r) + 1,) * 2)
            if r > 0:
                # thinning widens any dent in the ink by the disc's radius each side, into a notch: first fill
                # dents narrower than the disc (a closing), then thin
                ink = cv2.erode(cv2.erode(cv2.dilate(ink, disc), disc), disc)
            else:
                # thickening would raise faint specks on the sheet (a neighbour's edge) into ink: pieces of ink
                # smaller than a quarter of a pixel are dropped first
                n, lab, st, _ = cv2.connectedComponentsWithStats((ink > 0.5).astype(np.uint8), 8)
                small = [i for i in range(1, n) if st[i][4] < (PX / 2) ** 2]        # ink is in font units
                ink = np.where(np.isin(lab, small), 0, ink).astype(np.float32)
                ink = cv2.dilate(ink, disc)
        ox, oy = g['origin'][0] * k, g['origin'][1] * k
        dx, dy = (x0 - ox) * f, (oy - y0) * f                # the crop's top left corner, from the origin
        contours = [[(s[0],) + tuple((p[0] + dx, p[1] + dy) for p in s[1:]) for s in c]
                    for c in trace.trace(ink, SIGMA)]
        if g['char'] in SQUEEZE.get(font, ('',))[0]:
            _, (a, b), (c, d) = SQUEEZE[font]
            y = lambda v: c + (v - a) * (d - c) / (b - a) if v < b else v - (b - d)
            contours = [[(s[0],) + tuple((p[0], y(p[1])) for p in s[1:]) for s in cn] for cn in contours]
        out[g['char']] = (contours, g['source']['advance'] * PX)
    return out


def reaccent(font, G, strike):
    """the letters of REACCENT with the accent of another letter: one with the same accent (by its Unicode
    decomposition) whose bitmap accent has the same pixels, and that isn't itself in REACCENT. A letter keeps its own
    base; the accent, its outlines above the x-height, is moved to where the letter's bitmap has its accent"""
    import unicodedata
    gx = strike['x']                                       # the x-height, in pixels: the top of x's ink (Monaco's
    xh = gx['y'] - next(y for y, row in enumerate(gx['bits']) if row.any())   # boxes are all the strike's height)
    def accent(c):                                         # the bitmap's accent pixels, as (x, y up) from the origin
        g = strike[c]
        return {(g['x'] + x, g['y'] - y) for y, row in enumerate(g['bits']) for x, v in enumerate(row)
                if v and g['y'] - y > xh}
    mark = lambda c: unicodedata.decomposition(c).split()[-1:]
    norm = lambda a: frozenset((x - min(p[0] for p in a), y - min(p[1] for p in a)) for x, y in a)
    above = lambda c: max(p[1] for s in c for p in s[1:]) > xh * PX and min(p[1] for s in c for p in s[1:]) >= xh * PX - 10
    notes = []
    for t in REACCENT.get(font, ''):
        at = accent(t)
        donors = [d for d in G if len(d) == 1 and d != t and d not in REACCENT[font] and d in strike
                  and mark(d) == mark(t) and d.islower() == t.islower() and accent(d) and norm(accent(d)) == norm(at)]
        if not donors: raise SystemExit(f'{font}: no letter with the accent of {t!r}')
        d = donors[0]; ad = accent(d)
        dx = (min(p[0] for p in at) - min(p[0] for p in ad)) * PX
        dy = (min(p[1] for p in at) - min(p[1] for p in ad)) * PX
        base = [c for c in G[t][0] if not above(c)]
        mark_ = [[(s[0],) + tuple((p[0] + dx, p[1] + dy) for p in s[1:]) for s in c] for c in G[d][0] if above(c)]
        G[t] = (base + mark_, G[t][1])
        notes.append(f'{t} from {d}')
    return notes


def font(fontname, otf=True, data=None):
    G, strike, metrics = data
    family = NAMES[fontname]; style = 'Regular'
    psname = family.replace(' ', '') + '-' + style
    VERSION = VERSIONS[fontname]
    glyphs_, adv, cmap = {}, {}, {}
    for ch, (contours, a) in G.items():
        cp = CODES.get(fontname, {}).get(ch, None) or ord(ch)
        n = gname(chr(cp)); glyphs_[n] = contours; adv[n] = a; cmap[cp] = n
        for more in ALSO.get(ch, []) + ALSO_IN.get(fontname, {}).get(ch, []): cmap[more] = n
    glyphs_['space'] = []; adv['space'] = strike[' ']['adv'] * PX; cmap[0x20] = 'space'; cmap[0xA0] = 'space'
    w = strike.get(' ', {}).get('adv', 5) * PX
    glyphs_['.notdef'] = [[('L', (50, 0), (50, 700)), ('L', (50, 700), (w - 50, 700)), ('L', (w - 50, 700), (w - 50, 0)),
                           ('L', (w - 50, 0), (50, 0))]]
    adv['.notdef'] = w
    if fontname in MONO: adv = {n: MONO[fontname] * PX for n in adv}
    order = ['.notdef', 'space'] + sorted(n for n in glyphs_ if n not in ('.notdef', 'space'))
    UPM = SIZE[fontname] * PX
    fb = FontBuilder(UPM, isTTF=not otf)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    if otf:
        cs = {}
        for n in order:
            pen = T2CharStringPen(adv[n], None); draw(ReverseContourPen(pen), glyphs_[n]); cs[n] = pen.getCharString()
        fb.setupCFF(psname, {'FullName': family, 'FamilyName': family, 'Weight': 'Regular'}, cs, {})
    else:
        gl = {}
        for n in order:
            pen = TTGlyphPen(None); draw(pen, glyphs_[n], quad=True); gl[n] = pen.glyph()
        fb.setupGlyf(gl)
    lsb = {}; ymax = 0; ymin = 0
    for n in order:
        bp = BoundsPen(None); draw(bp, glyphs_[n], quad=not otf)
        lsb[n] = int(np.floor(bp.bounds[0])) if bp.bounds else 0
        if bp.bounds: ymin = min(ymin, bp.bounds[1]); ymax = max(ymax, bp.bounds[3])
    fb.setupHorizontalMetrics({n: (adv[n], lsb[n]) for n in order})
    # the bitmap's own ascender and descender: lines a bitmap em apart, as on the Mac
    asc, desc = metrics['ascender'] * PX, metrics['descender'] * PX
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
    name, designer, year = ORIGINAL[fontname]
    fb.setupNameTable({
        'familyName': family, 'styleName': style, 'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': family,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': f'Traced from an upscaling of the {name} bitmap font ({designer}, {year}).',
        'description': DESCRIPTION.get(fontname) or
                       f'A high-resolution recreation of the classic Mac bitmap font {name} '
                       f'{SIZE[fontname]}, on its metrics: set at {SIZE[fontname]} pt, its advances fall on '
                       f'the bitmap\'s pixels.',
    })
    bbox = lambda c: BoundsPen(None)
    def box(ch):
        bp = BoundsPen(None); draw(bp, glyphs_[gname(ch)]); return bp.bounds
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(box('x')[3])), sCapHeight=int(round(box('H')[3])), usWeightClass=400,
                achVendID='NONE', fsType=0, fsSelection=0x40 | 0x80, version=4)
    fb.setupPost(isFixedPitch=int(fontname in MONO))
    if fontname in MONO:                  # PANOSE: Latin text, monospaced
        fb.font['OS/2'].panose.bFamilyType = 2; fb.font['OS/2'].panose.bProportion = 9
    fb.font['head'].fontRevision = float(VERSION)
    d = os.path.join(ROOT, 'fonts', 'otf' if otf else 'ttf')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f'{psname}.{"otf" if otf else "ttf"}')
    fb.save(path)
    if not otf: autohint(path)
    print('  wrote', os.path.relpath(path, ROOT), len(order), 'glyphs')


if __name__ == '__main__':
    for f in [a for a in sys.argv[1:] if a in VERSIONS] or list(VERSIONS):
        G = glyphs(f)
        strike, metrics = bitmap.strike(f)
        notes = reaccent(f, G, strike)
        if notes: print(f'{f}: accents', ', '.join(notes))
        missing = sorted(c for c in strike if c not in G and c not in ' \xa0' + MOVED.get(f, '')
                         and not any(ord(c) in ALSO.get(g, []) for g in G))
        print(f'{f}: {len(G)} characters traced; in the bitmap but not on the sheet: {"".join(missing) or "none"}')
        data = (G, strike, metrics)
        font(f, True, data); font(f, False, data)
