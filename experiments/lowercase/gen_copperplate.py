"""Generate a plausible lower case for Executive Copperplate Gothic 1 (prototype, not a revival).

Copperplate Gothic never had a lower case, so there is nothing to check it against: it is drawn from what
the capitals and small capitals determine. The small capitals already are c o s v w x z; the rest are
stroked skeletons at the small capitals' weight, with the face's flared ends, on its x-height (the small
capitals' height) and cap height, and in the Executive's widths of 2-5 units of 1/36 inch.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glyphpoly import glyph_poly
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import LineString, Polygon, MultiPolygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'executive/fonts/ttf/ExecutiveCopperplateGothic1-Regular.ttf')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'CopperplateLowerProto.ttf')

UNIT = 1000 * 64 / 360      # 1/36 inch at the face's size: 177.8 units; widths are 2-5 of them
SW = 68                     # stroke width (the small capitals' stems are 60-72, bars 55-60)
R2 = SW / 2
XH = 357                    # x-height: the small capitals' height
ASC = 627                   # ascenders reach the cap height
DESC = -190
FLARE_W = 1.3 * SW         # the flared ends of the face's strokes

GUIDES = (DESC, 0, XH, ASC)

def flare(p, ang, tail=2.4):
    """A flared end whose outer edge is at p, for a stroke heading at `ang` degrees: the stroke swells
    over its last stretch, like the face's (whose serifs the typewriter's ink has rounded into flares)."""
    w0, w1 = SW / 2, FLARE_W / 2
    t = tail * SW
    shape = Polygon([(-t, -w0), (-0.375 * t, -w0 - 2), (-0.25 * SW, -w1 + 4), (0, -w1),
                     (0, w1), (-0.25 * SW, w1 - 4), (-0.375 * t, w0 + 2), (-t, w0)])
    shape = shape.buffer(-7, join_style='round').buffer(7, join_style='round')
    return affinity.translate(affinity.rotate(shape, ang, origin=(0, 0)), p[0], p[1])

def stroke(pts, ends=(True, True), cap='flat'):
    """A stroke along pts; ends says which ends are free (flared) and which join something.

    Coordinates are stroke centres. A free end is carried out to the outer edge: a steep stroke to the
    guide line it is near (baseline, x-height, ascender, descender), cut level with it as the capitals'
    diagonals are; a shallow one by half a stroke."""
    pts = [tuple(p) for p in pts]
    clips, flares = [], []
    for free, i, j in ((ends[0], 0, 1), (ends[1], -1, -2)):
        if not free:
            continue
        p, q = pts[i], pts[j]
        dx, dy = p[0] - q[0], p[1] - q[1]
        n = math.hypot(dx, dy)
        curved = len(pts) > 2
        if abs(dy) > abs(dx) and not curved:   # steep and straight: end on a guide line, cut level
            ty = min(GUIDES, key=lambda g: abs(g - (p[1] + math.copysign(R2, dy))))
            if abs(ty - p[1]) > 2 * SW:
                ty = p[1] + math.copysign(R2, dy)
            e = (p[0] + dx / dy * (ty - p[1]), ty)
            far = e[1] + math.copysign(400, dy)
            clips.append(box(-2000, min(ty, far), 3000, max(ty, far)))
            pts[i] = (e[0] + dx / n * SW, e[1] + dy / n * SW)    # overshoot, then cut
            # the swell follows the stroke; carried past the line and cut level with it like the stroke
            fe = (e[0] + dx / n * 0.5 * SW, e[1] + dy / n * 0.5 * SW)
            flares.append(flare(fe, math.degrees(math.atan2(dy, dx))).difference(clips[-1]))
        else:   # shallow or curved: carry out a little, swell along the stroke (briefly, on a curve)
            e = (p[0] + dx / n * R2 * 0.6, p[1] + dy / n * R2 * 0.6)
            pts[i] = e
            flares.append(flare(e, math.degrees(math.atan2(dy, dx)), 0.9 if curved else 2.4))
    g = LineString(pts).buffer(R2, cap_style='flat', join_style='round', quad_segs=12)
    for c in clips:
        g = g.difference(c)
    parts = [g, *flares]
    for free, p in ((ends[0], pts[0]), (ends[1], pts[-1])):
        if not free:   # a joined end gets a round cap so it meets the other stroke cleanly
            parts.append(Polygon(arc(p[0], p[1], R2, R2, 0, 360, 24, 2)))
    return unary_union(parts)

def arc(cx, cy, rx, ry, a0, a1, n=48, e=2.3):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(a), math.sin(a)
        pts.append((cx + rx * math.copysign(abs(c) ** (2 / e), c), cy + ry * math.copysign(abs(s) ** (2 / e), s)))
    return pts

def bowl(x0, x1, y0=0, y1=XH):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pts = arc(cx, cy, (x1 - x0) / 2 - R2, (y1 - y0) / 2 - R2, 0, 360, 96)
    return Polygon(pts).buffer(R2, quad_segs=12).difference(Polygon(pts).buffer(-R2, quad_segs=12))

def arch(x0, x1, spring, top=XH):
    return stroke(arc((x0 + x1) / 2, spring, (x1 - x0) / 2, top - R2 - spring, 180, 0, 48), (False, False), 'round')

def dot(x, y):
    return box(x - 40, y - 34, x + 40, y + 34).buffer(-12).buffer(14)

# Boxes the letters are drawn in, by width: the small capitals' ink runs from about 60 to (advance - 50).
W3 = (65, 470)    # 3 units, 533
W2 = (60, 290)    # 2 units, 356
W4 = (65, 645)    # 4 units, 711

def letters():
    G = {}
    L, R = W3[0] + R2, W3[1] - R2
    spring = XH - 170
    G['n'] = (533, unary_union([stroke([(L, XH - R2), (L, R2)], (True, True)), arch(L, R, spring),
                                stroke([(R, spring), (R, R2)], (False, True))]))
    G['h'] = (533, unary_union([stroke([(L, ASC - R2), (L, R2)]), arch(L, R, spring),
                                stroke([(R, spring), (R, R2)], (False, True))]))
    G['u'] = (533, affinity.rotate(G['n'][1], 180, origin=((L + R) / 2, XH / 2)))
    a, m4, b = W4[0] + R2, (W4[0] + W4[1]) / 2, W4[1] - R2
    G['m'] = (711, unary_union([stroke([(a, XH - R2), (a, R2)]), arch(a, m4, spring), arch(m4, b, spring),
                                stroke([(m4, spring), (m4, R2)], (False, True)),
                                stroke([(b, spring), (b, R2)], (False, True))]))
    G['r'] = (356, unary_union([stroke([(W2[0] + R2, XH - R2), (W2[0] + R2, R2)]),
                                stroke(arc(W2[0] + R2 + 130, spring, 130, XH - R2 - spring, 180, 60, 24),
                                       (False, True), 'round')]))
    G['d'] = (533, unary_union([bowl(W3[0], R + R2), stroke([(R, ASC - R2), (R, R2)])]))
    G['q'] = (533, unary_union([bowl(W3[0], R + R2), stroke([(R, XH - R2), (R, DESC + R2)], (False, True))]))
    G['b'] = (533, affinity.scale(G['d'][1], -1, 1, origin=(sum(W3) / 2, 0)))
    G['p'] = (533, affinity.scale(G['q'][1], -1, 1, origin=(sum(W3) / 2, 0)))
    G['g'] = (533, unary_union([bowl(W3[0], R + R2), stroke([(R, XH - R2), (R, DESC + 110)], (False, False), 'round'),
                                stroke(arc(R - 190, DESC + 110, 190, 110 - R2, 0, -140, 30), (False, True), 'round')]))
    # a: two-storey, as gothics of Copperplate's time had
    G['a'] = (533, unary_union([
        stroke(arc((L + R) / 2 - 10, XH - 110, (R - L) / 2 + 10, 110 - R2, 155, 0, 30) + [(R, R2)], (True, True), 'round'),
        bowl(W3[0], R + R2, 0, 230)]))
    ring = bowl(W3[0], W3[1])
    cut = box(sum(W3) / 2 + 70, -50, 700, 145)   # open the lower right; the lower arm ends heading right
    G['e'] = (533, unary_union([ring.difference(cut), stroke([(W3[0] + R2, 180), (W3[1] - R2, 180)], (False, False)),
                                flare((sum(W3) / 2 + 70, R2 - 2), 0)]))
    x = (W2[0] + W2[1]) / 2
    G['i'] = (356, unary_union([stroke([(x, XH - R2), (x, R2)]), dot(x, XH + 115)]))
    G['l'] = (356, stroke([(x, ASC - R2), (x, R2)]))
    G['j'] = (356, unary_union([stroke([(x + 40, XH - R2), (x + 40, DESC + 100)], (True, False), 'round'),
                                stroke(arc(x - 60, DESC + 100, 100, 100 - R2, 0, -160, 24), (False, True), 'round'),
                                dot(x + 40, XH + 115)]))
    G['t'] = (356, unary_union([stroke([(W2[0] + 90, XH + 130), (W2[0] + 90, 110)], (True, False), 'round'),
                                stroke(arc(W2[0] + 200, 110, 110, 110 - R2, 180, 280, 20), (False, True), 'round'),
                                stroke([(W2[0], XH - R2), (W2[1], XH - R2)])]))
    G['f'] = (356, unary_union([stroke([(W2[0] + 90, R2), (W2[0] + 90, ASC - 120)], (True, False), 'round'),
                                stroke(arc(W2[0] + 200, ASC - 120, 110, 120 - R2, 180, 40, 20), (False, True), 'round'),
                                stroke([(W2[0], XH - R2), (W2[1], XH - R2)])]))
    G['k'] = (533, unary_union([stroke([(L, ASC - R2), (L, R2)]),
                                stroke([(R, XH - R2), (L + 20, 140)], (True, False)),
                                stroke([(L + 150, 210), (R + 10, R2)], (False, True))]))
    G['y'] = (533, unary_union([stroke([(W3[0] + 20, XH - R2), ((W3[0] + W3[1]) / 2, 30)], (True, False)),
                                stroke([(W3[1] - 20, XH - R2), (W3[0] + 60, DESC + R2)])]))
    return G

KEEP = 'cosvwxz'

def write_glyph(font, name, adv, geom):
    pen = TTGlyphPen(None)
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    for p in polys:
        p = orient(p.simplify(1.5), sign=-1.0)
        for ring in [p.exterior, *p.interiors]:
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(pts[0])
            for q in pts[1:]: pen.lineTo(q)
            pen.closePath()
    font['glyf'][name] = pen.glyph()
    font['hmtx'][name] = (adv, round(geom.bounds[0]))

def main():
    f = TTFont(SRC)
    # the lower-case keys' small-capital forms map elsewhere in the source: drop any substitutions on them
    for ch, (adv, geom) in letters().items():
        assert ch not in KEEP
        write_glyph(f, ch, adv, geom.buffer(0))
    for rec in f['name'].names:
        if rec.nameID in (1, 3, 4, 6, 16):
            s = rec.toUnicode()
            rec.string = (s.replace('Executive Copperplate Gothic 1', 'Copperplate Lower Proto')
                           .replace('ExecutiveCopperplateGothic1', 'CopperplateLowerProto'))
    f.save(OUT)
    print('wrote', OUT)

if __name__ == '__main__':
    main()
