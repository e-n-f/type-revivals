"""The bitmap fonts the recreations match: each character's pixels and metrics, read from its .dfont.

The OS X .dfont versions of the classic Mac bitmap fonts hold an 'sfnt' resource with Apple's bitmap-only tables
(bhed, bloc, bdat: one strike of 1-bit glyphs). Their 'maxp' table carries 26 stray bytes after its 6, which
fontTools rejects, so it is cut to its 6 bytes before the font is read.

A bitmap font converted to TrueType as squares of outline, one a pixel (X11's Fixed, from bitmap-upscaling), is
read from its outlines instead (outline_strike()).
"""
import io, os
import numpy as np
from fontTools.misc.macRes import ResourceReader
from fontTools.ttLib import TTFont
from fontTools.ttLib.sfnt import SFNTReader, SFNTWriter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
DFONT = {'athens': 'Athens_22.dfont', 'chicago': 'Chicago_15.dfont', 'geneva': 'Geneva_15.dfont',
         'monaco': 'Monaco_15.dfont', 'london': 'London_20.dfont',
         'boston': 'Boston_20.dfont', 'toronto': 'Toronto_15.dfont', 'newyork12': 'NewYork_15.dfont', 'newyork18': 'NewYork_21.dfont'}


def sfnt(font):
    """the font's sfnt resource as a TTFont"""
    data = ResourceReader(os.path.join(ROOT, 'scans', DFONT[font]))['sfnt'][0].data
    r = SFNTReader(io.BytesIO(data))
    tables = {t: r[t] for t in r.tables}
    tables['maxp'] = tables['maxp'][:6]                 # version 0.5: numGlyphs only
    buf = io.BytesIO(); w = SFNTWriter(buf, len(tables), sfntVersion=r.sfntVersion)
    for t, v in tables.items(): w[t] = v
    w.close(); buf.seek(0)
    return TTFont(buf)


def outline_strike(path, px):
    """strike() for a TrueType font whose glyphs are squares px font units across, one a pixel"""
    from fontTools.pens.recordingPen import RecordingPen
    import cv2
    f = TTFont(path); gs = f.getGlyphSet(); out = {}
    for cp, name in f.getBestCmap().items():
        pen = RecordingPen(); gs[name].draw(pen)
        polys, cur = [], []
        for op, args in pen.value:
            if op == 'moveTo': cur = [args[0]]
            elif op in ('lineTo', 'qCurveTo', 'curveTo'): cur.extend(args)
            else: polys.append(np.array(cur, float) / px); cur = []
        adv = int(round(gs[name].width / px))
        if not polys:
            out[chr(cp)] = dict(bits=np.zeros((0, 0), np.uint8), x=0, y=0, w=0, h=0, adv=adv, name=name); continue
        x0 = int(np.floor(min(q[:, 0].min() for q in polys))); x1 = int(np.ceil(max(q[:, 0].max() for q in polys)))
        y0 = int(np.floor(min(q[:, 1].min() for q in polys))); y1 = int(np.ceil(max(q[:, 1].max() for q in polys)))
        S = 8                                           # filled at 8 times, each pixel's square averaged
        m = np.zeros(((y1 - y0) * S, (x1 - x0) * S), np.uint8)
        cv2.fillPoly(m, [np.round(np.c_[(q[:, 0] - x0) * S, (y1 - q[:, 1]) * S]).astype(np.int32) for q in polys], 1)
        bits = (m.reshape(y1 - y0, S, x1 - x0, S).mean((1, 3)) > 0.5).astype(np.uint8)
        out[chr(cp)] = dict(bits=bits, x=x0, y=y1, w=x1 - x0, h=y1 - y0, adv=adv, name=name)
    upem = f['head'].unitsPerEm
    return out, dict(ppem=int(round(upem / px)), ascender=int(round(f['hhea'].ascent / px)),
                     descender=int(round(f['hhea'].descent / px)))


OUTLINE_PX = {}             # font units a pixel, of a font read from its outlines (outline_strike())


def strike(font):
    """{char: dict(bits: rows of 0/1, top row first; x: left, y: top above the baseline; w, h; adv)} in pixels,
    and the strike's ppem, ascender and descender"""
    if DFONT[font].endswith('.ttf'):
        return outline_strike(os.path.join(ROOT, 'scans', DFONT[font]), OUTLINE_PX[font])
    f = sfnt(font)
    cmap = f.getBestCmap()
    st = f['bloc'].strikes[0].bitmapSizeTable
    out = {}
    data = f['bdat'].strikeData[0]
    # a monospaced strike (Monaco's) keeps one set of metrics for all its glyphs in the index, not in each glyph
    shared = {n: sub.metrics for sub in f['bloc'].strikes[0].indexSubTables if hasattr(sub, 'metrics')
              for n in sub.names}
    for cp, name in sorted(cmap.items()):
        if cp < 0x20 or name not in data: continue
        b = data[name]; b.decompile()
        m = b.metrics if 'metrics' in b.__dict__ else shared[name]
        bits = np.zeros((m.height, m.width), np.uint8)
        for y in range(m.height):
            row = b.getRow(y, bitDepth=1, metrics=m)
            for x in range(m.width): bits[y, x] = (row[x // 8] >> (7 - x % 8)) & 1
        x, y, adv = ((m.BearingX, m.BearingY, m.Advance) if hasattr(m, 'BearingX')        # small metrics
                     else (m.horiBearingX, m.horiBearingY, m.horiAdvance))              # big metrics
        out[chr(cp)] = dict(bits=bits, x=x, y=y, w=m.width, h=m.height, adv=adv, name=name)
    return out, dict(ppem=st.ppemY, ascender=st.hori.ascender, descender=st.hori.descender)
