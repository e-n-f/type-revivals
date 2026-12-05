"""Generate figures for Hit Parade, which has none (experiment).

    python3 gen_hitparade.py <hit-parade.ttf> [out.ttf]

Each figure is assembled from parts of the font's own letters, so it carries their contrast, curves and
terminals:

    0  the O, narrowed            5  E's top arm, a stem, the S's lower half
    1  the I, with a flag         6  the C's upper half over a narrowed o
    2  the ?'s hook, Z's base     7  the Z without its base
    3  the B without its stem     8  two narrowed o's, stacked
    4  stems and bars at the      9  the 6 turned round
       face's two weights

Narrowing keeps the stems' weight: a part is scaled across by f, then thickened sideways only (a Minkowski
sum with a horizontal segment) by stem * (1 - f) / 2, so thin horizontal strokes stay thin.
All figures are lining, at the cap height, and on one width, as metal type's figures were.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lowercase'))
from glyphpoly import glyph_poly
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import Polygon, MultiPolygon, LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity

SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'HitParadeDigitsProto.ttf')

CAP = 700
STEM = 105          # vertical strokes (I 97, O 101-112, l 84)
HAIR = 52           # horizontal strokes (O 53, E 49)
ADV = 600           # every figure's width
INK = (55, 545)     # where the figures' ink sits in the cell

def hthick(g, d, n=16):
    """Thicken sideways only, by d on each side."""
    if d <= 0:
        return g
    return unary_union([affinity.translate(g, -d + 2 * d * i / n, 0) for i in range(n + 1)])

def narrow(g, f):
    x0 = g.bounds[0]
    return hthick(affinity.scale(g, f, 1, origin=(x0, 0)), STEM * (1 - f) / 2)

def fit(g, x0=INK[0], x1=INK[1], y0=None, y1=None):
    """Narrow (or widen) g to span x0..x1, then place it there; optionally scale it vertically too."""
    gx0, gy0, gx1, gy1 = g.bounds
    if y0 is not None:
        k = (y1 - y0) / (gy1 - gy0)
        g = affinity.translate(affinity.scale(g, 1, k, origin=(0, gy0)), 0, y0 - gy0)
    gx0, _, gx1, _ = g.bounds
    target = x1 - x0
    # solve f * w + STEM * (1 - f) = target for the narrowing factor
    w = gx1 - gx0
    f = (target - STEM) / (w - STEM)
    g = narrow(g, f)
    return affinity.translate(g, x0 - g.bounds[0], 0)

def scaled(g, k):
    """Scale uniformly by k, then thicken by the stroke lost, so that it keeps the face's weights:
    stems by STEM * (1 - k), hairlines by HAIR * (1 - k)."""
    g = affinity.scale(g, k, k, origin=(0, 0))
    g = hthick(g, STEM * (1 - k) / 2)
    return unary_union([affinity.translate(g, 0, -HAIR * (1 - k) / 2 + HAIR * (1 - k) * i / 8) for i in range(9)])

def counters(g):
    """The enclosed counters of g, as one region."""
    polys = g.geoms if isinstance(g, MultiPolygon) else [g]
    return unary_union([Polygon(r) for p in polys for r in p.interiors] or [Polygon()])

def taper(pts, w0, w1):
    """A stroke along pts whose width runs from w0 to w1."""
    out_l, out_r = [], []
    n = len(pts)
    for i, p in enumerate(pts):
        q0 = pts[max(i - 1, 0)]; q1 = pts[min(i + 1, n - 1)]
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        L = math.hypot(dx, dy) or 1
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        out_l.append((p[0] - dy / L * w, p[1] + dx / L * w))
        out_r.append((p[0] + dy / L * w, p[1] - dx / L * w))
    return Polygon(out_l + out_r[::-1]).buffer(0)

def bezier(p0, p1, p2, p3, n=24):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (i / n for i in range(n + 1))]

def build(gs):
    P = lambda n: glyph_poly(gs, n).buffer(0)
    G = {}
    # 0: the O, narrowed
    G['zero'] = fit(P('O'))
    # 1: the I, its top left serif replaced by a flag
    I = P('I')
    ix0, _, ix1, _ = I.bounds
    stem_l, stem_r = 147, 244
    one = I.difference(box(ix0 - 10, 560, stem_l, 800))
    flag = taper(bezier((stem_l + 20, 680), (110, 640), (60, 600), (20, 560)), 70, 18)
    one = unary_union([one, flag])
    G['one'] = affinity.translate(one, (ADV - (stem_l + stem_r)) / 2 - 0, 0)
    # 2: the ?'s hook over a diagonal and the Z's base
    q = P('question')
    qx0, qy0, qx1, qy1 = q.bounds
    hook = q.intersection(box(qx0 - 10, qy0 + 0.55 * (qy1 - qy0), qx1 + 10, qy1 + 10))
    hook = fit(hook, INK[0] + 10, INK[1] - 10, 330, CAP + 6)
    Z = P('Z')
    zx0, _, zx1, _ = Z.bounds
    base = fit(Z.intersection(box(zx0 - 10, -10, zx1 + 10, 70)), INK[0], INK[1])
    hb = hook.bounds
    diag = taper([(hb[2] - 62, 360), (INK[0] + 250, 200), (INK[0] + 40, 40)], 104, 60)
    G['two'] = unary_union([hook, diag, base])
    # 3: the B without its stem
    B = P('B')
    bx0, _, bx1, _ = B.bounds
    three = B.intersection(box(255, -10, bx1 + 10, 800))
    three = three.difference(box(250, 300, 360, 420))        # shorten the middle bar
    G['three'] = fit(three, INK[0] + 30, INK[1])
    # 4: a stem with the I's foot, a thin diagonal and a thin bar
    stem_x = 390
    foot = I.intersection(box(ix0 - 10, -10, ix1 + 10, 300))
    foot = affinity.translate(foot, stem_x - (stem_l + stem_r) / 2, 0)
    four = unary_union([
        foot, box(stem_x - STEM / 2, 100, stem_x + STEM / 2, CAP - 10),
        taper([(stem_x - STEM / 2 + 20, CAP - 5), (INK[0] + 10, 215)], 62, 48),
        box(INK[0], 200, INK[1], 200 + HAIR + 8)])
    G['four'] = four.intersection(box(INK[0] - 10, -10, INK[1] + 10, CAP + 2))
    # 5: E's top arm with its serif, a stem, the S's lower half
    S = P('S')
    sx0, sy0, sx1, sy1 = S.bounds
    lower = fit(S.intersection(box(sx0 - 10, -10, sx1 + 10, 0.55 * (sy1 - sy0))), INK[0], INK[1])
    E = P('E')
    ex0, _, ex1, _ = E.bounds
    arm = E.intersection(box(330, 560, ex1 + 10, 760))
    arm = affinity.translate(arm, INK[1] - arm.bounds[2], 0)
    left = lower.bounds[0]
    stem5 = box(left + 30, 330, left + 30 + STEM * 0.9, CAP - 2)
    bar = box(left + 30, CAP - HAIR - 4, arm.bounds[0] + 30, CAP - 2)
    G['five'] = unary_union([lower, arm, stem5, bar])
    # 6: the C's upper half over a narrowed o
    o = P('o')
    loop = fit(o, INK[0], INK[1], 0, 0.64 * CAP)
    C = P('C')
    cx0, cy0, cx1, cy1 = C.bounds
    upper = fit(C.intersection(box(cx0 - 10, 0.5 * (cy0 + cy1), cx1 + 10, cy1 + 10)), INK[0], INK[1] + 10)
    upper = affinity.translate(upper, 0, 0)
    joint = taper([(INK[0] + STEM / 2, 0.5 * (cy0 + cy1) + 5), (INK[0] + STEM / 2, 0.3 * CAP)], STEM, STEM)
    G['six'] = unary_union([loop, upper, joint]).difference(counters(loop))
    # 9: the 6 turned round
    G['nine'] = affinity.rotate(G['six'], 180, origin=(ADV / 2, CAP / 2 + 3))
    # 7: the Z without its base
    cut_y = 80
    seven = Z.difference(box(zx0 - 10, -10, zx1 + 10, cut_y))
    seven = seven.difference(box(zx0 + 0.55 * (zx1 - zx0), -10, zx1 + 10, 300))   # the base's upturned end
    def span(y):   # the diagonal's extent at height y (the leftmost piece)
        s_ = seven.intersection(LineString([(zx0 - 10, y), (zx1 + 10, y)]))
        g = min(getattr(s_, 'geoms', [s_]), key=lambda g: g.bounds[0])
        return g.bounds[0], g.bounds[2]
    a0, a1 = span(cut_y + 2)
    b0, b1 = span(cut_y + 120)
    dx = (a0 - b0) / 120 * cut_y              # carry the diagonal on to the baseline along its slope
    seven = unary_union([seven, Polygon([(a0, cut_y + 2), (a1, cut_y + 2), (a1 + dx, 0), (a0 + dx, 0)])])
    G['seven'] = fit(seven, INK[0], INK[1])
    # 8: two narrowed o's
    top = fit(o, INK[0] + 40, INK[1] - 40, 0.44 * CAP, CAP + 6)
    bot = fit(o, INK[0], INK[1], -6, 0.56 * CAP)
    # each loop is cut away where it crosses the other's counter, so the two meet at a waist
    G['eight'] = unary_union([top.difference(counters(bot)), bot.difference(counters(top))])
    return G

def write_glyph(font, name, geom, code):
    geom = geom.buffer(0)
    pen = TTGlyphPen(None)
    parts = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    biggest = max(p.area for p in parts)
    for p in parts:
        if p.area < 0.02 * biggest:      # leftover fragments of the parts, such as the B's serif
            continue
        p = orient(p.simplify(0.8), sign=-1.0)
        for ring in [p.exterior, *p.interiors]:
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(pts[0])
            for q in pts[1:]: pen.lineTo(q)
            pen.closePath()
    geom = geom.buffer(6, join_style='round').buffer(-6, join_style='round')   # heal slivers at the joins
    if name not in font.getGlyphOrder():
        font.setGlyphOrder(font.getGlyphOrder() + [name])
    font['glyf'][name] = pen.glyph()
    font['hmtx'][name] = (ADV, round(geom.bounds[0]))
    for t in font['cmap'].tables:
        if t.isUnicode():
            t.cmap[code] = name

def main():
    f = TTFont(SRC)
    G = build(f.getGlyphSet())
    names = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    for i, n in enumerate(names):
        write_glyph(f, n, G[n], 0x30 + i)
    f['maxp'].numGlyphs = len(f.getGlyphOrder())
    for rec in f['name'].names:
        if rec.nameID in (1, 3, 4, 6, 16):
            rec.string = rec.toUnicode().replace('Hit Parade', 'Hit Parade Digits Proto').replace('HitParade', 'HitParadeDigitsProto')
    f.save(OUT)
    print('wrote', OUT)

if __name__ == '__main__':
    main()
