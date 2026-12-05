"""Generate a lower case for Highway 61 Revisited Series D from its capitals alone (experiment).

    python3 gen_highway.py <Highway61Revisited-D.ttf> [out.ttf]

Series D's real-world lower case is a modern addition: the 1966 sheets give a lower case only for E(M),
and Highway 61 Revisited derives D's from it. This instead ignores E(M) and draws D's lower case from D's
capitals, to compare the two kinds of guess.

- Small capitals are made from the capitals by the rule that keeps the stroke: scale uniformly by
  s = (x-height - stroke) / (cap height - stroke), then offset outward by stroke * (1 - s) / 2. The result
  sits exactly on the baseline and x-height with the capitals' stroke. c o s v w x z are these; k takes
  the small K's arms; b d p q g take the small O as their bowl.
- The rest are stroked skeletons at the capitals' stroke, with flat ends; steep straight ends are cut level
  with the baseline, x-height, ascender or descender, as the capitals' diagonals are.
- Heights are the font's: x-height 525, ascenders at the cap height (690), descenders 230.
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

SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'HighwayDLowerProto.ttf')

SW = 107.81               # Series D's stroke (1961 table)
R2 = SW / 2
CAP, XH, ASC, DESC = 690, 525, 690, -230
GUIDES = (DESC, 0, XH, ASC)
S = (XH - SW) / (CAP - SW)        # 0.716
D = SW * (1 - S) / 2              # 15.3

def small(gs, name):
    """The capital as a small capital with the capitals' stroke."""
    g = affinity.scale(glyph_poly(gs, name), S, S, origin=(0, 0))
    g = g.buffer(D, join_style='mitre', mitre_limit=4)
    return affinity.translate(g, 0, D)

def arc(cx, cy, rx, ry, a0, a1, n=48):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def stroke(pts, ends=(True, True)):
    """Flat-ended stroke through stroke centres; a free steep straight end is carried to the guide line
    it is near and cut level; a joined end is rounded so that it meets its neighbour cleanly."""
    pts = [tuple(p) for p in pts]
    clips = []
    for free, i, j in ((ends[0], 0, 1), (ends[1], -1, -2)):
        if not free:
            continue
        p, q = pts[i], pts[j]
        dx, dy = p[0] - q[0], p[1] - q[1]
        n = math.hypot(dx, dy)
        if len(pts) == 2 and abs(dy) > abs(dx):
            ty = min(GUIDES, key=lambda g: abs(g - (p[1] + math.copysign(R2, dy))))
            if abs(ty - p[1]) > 2 * SW:
                ty = p[1] + math.copysign(R2, dy)
            e = (p[0] + dx / dy * (ty - p[1]), ty)
            pts[i] = (e[0] + dx / n * SW, e[1] + dy / n * SW)
            far = ty + math.copysign(500, dy)
            clips.append(box(-2000, min(ty, far), 3000, max(ty, far)))
    g = LineString(pts).buffer(R2, cap_style='flat', join_style='round', quad_segs=16)
    for c in clips:
        g = g.difference(c)
    for free, p in ((ends[0], pts[0]), (ends[1], pts[-1])):
        if not free:
            g = g.union(Polygon(arc(p[0], p[1], R2, R2, 0, 360, 32)))
    return g

def build(gs):
    o = small(gs, 'O')
    ox0, _, ox1, _ = o.bounds
    G = {}
    for c in 'cosvwxz':
        G[c] = small(gs, c.upper())
    # n: stem plus an arch whose outer curve is the small o's top half; u is n turned round
    w = ox1 - ox0                      # the o's width
    L, R = R2, w - R2                  # stem centres, in a box from 0 to w
    spring = XH - (w / 2)
    arch = stroke(arc(w / 2, spring, w / 2 - R2, XH - R2 - spring, 180, 0), (False, False))
    G['n'] = unary_union([stroke([(L, XH - R2), (L, R2)]), arch, stroke([(R, spring), (R, R2)], (False, True))])
    G['h'] = unary_union([stroke([(L, ASC - R2), (L, R2)]), arch, stroke([(R, spring), (R, R2)], (False, True))])
    G['u'] = affinity.rotate(G['n'], 180, origin=(w / 2, XH / 2))
    # m: two arches in 1.6 o-widths
    mw = 1.6 * w
    a, mid, b = R2, mw / 2, mw - R2
    sp2 = XH - (mid - a) / 2 - R2
    G['m'] = unary_union([stroke([(a, XH - R2), (a, R2)]),
                          stroke(arc((a + mid) / 2, sp2, (mid - a) / 2, XH - R2 - sp2, 180, 0), (False, False)),
                          stroke(arc((mid + b) / 2, sp2, (b - mid) / 2, XH - R2 - sp2, 180, 0), (False, False)),
                          stroke([(mid, sp2), (mid, R2)], (False, True)), stroke([(b, sp2), (b, R2)], (False, True))])
    G['r'] = unary_union([stroke([(R2, XH - R2), (R2, R2)]),
                          stroke(arc(R2 + 0.6 * w / 2, spring, 0.6 * w / 2, XH - R2 - spring, 180, 55, 24), (False, True))])
    # bowls: the small o, with a stem on its right edge
    bo = affinity.translate(o, -ox0, 0)
    sx = w - R2
    G['d'] = unary_union([bo, stroke([(sx, ASC - R2), (sx, R2)])])
    G['q'] = unary_union([bo, stroke([(sx, XH - R2), (sx, DESC + R2)])])
    G['b'] = affinity.scale(G['d'], -1, 1, origin=(w / 2, 0))
    G['p'] = affinity.scale(G['q'], -1, 1, origin=(w / 2, 0))
    hook = 0.55 * w
    G['g'] = unary_union([bo, stroke([(sx, XH - R2), (sx, DESC + hook / 2 + 10)], (True, False)),
                          stroke(arc(sx - hook, DESC + hook / 2 + 10, hook, hook / 2 + 10 - R2, 0, -125, 30), (False, True))])
    # a: two-storey; top arc into the right stem, bowl of the lower 55 %
    bowl_h = 0.62 * XH
    ring = Polygon(arc(w / 2, bowl_h / 2, w / 2 - R2, bowl_h / 2 - R2, 0, 360, 96))
    G['a'] = unary_union([
        stroke(arc(w / 2, XH - 0.42 * w, w / 2 - R2, 0.42 * w - R2, 150, 0, 30) + [(sx, R2)]),
        ring.buffer(R2).difference(ring.buffer(-R2))])
    # e: the o, open at the lower right, with a bar
    # the bar sits so that the eye above it is as tall as the gap under it is wide
    eye = 0.3 * (XH - 2 * SW)
    bar = XH - SW - eye - R2
    cut = box(0.6 * w, -50, w + 100, bar - R2)
    G['e'] = unary_union([bo.difference(cut), box(0, bar - R2, w, bar + R2).intersection(Polygon(bo.exterior))])
    # i l j t f
    G['l'] = stroke([(R2, ASC - R2), (R2, R2)])
    dot = box(0, ASC - SW * 1.1, SW, ASC)
    G['i'] = unary_union([stroke([(R2, XH - R2), (R2, R2)]), dot])
    jh = 0.45 * w
    G['j'] = unary_union([stroke([(jh + R2, XH - R2), (jh + R2, DESC + jh)], (True, False)),
                          stroke(arc(R2, DESC + jh, jh, jh - R2, 0, -110, 24), (False, True)),
                          affinity.translate(dot, jh, 0)])
    th = 0.42 * w
    G['t'] = unary_union([stroke([(th, XH + 130), (th, th)], (True, False)),
                          stroke(arc(th + th, th, th, th - R2, 180, 285, 24), (False, True)),
                          stroke([(0, XH - R2), (2 * th + R2 * 0.6, XH - R2)], (False, False))]).intersection(box(-R2, -50, 3 * th, 900))
    G['f'] = unary_union([stroke([(th, R2), (th, ASC - th)], (True, False)),
                          stroke(arc(th + th, ASC - th, th, th - R2, 180, 75, 24), (False, True)),
                          stroke([(0, XH - R2), (2 * th + R2 * 0.6, XH - R2)], (False, False))]).intersection(box(-R2, -50, 3 * th, 900))
    # k: the small K's arms on an ascender stem
    k = small(gs, 'K')
    kx0 = k.bounds[0]
    G['k'] = unary_union([affinity.translate(k, -kx0, 0), stroke([(R2, ASC - R2), (R2, R2)])])
    # y: v whose right arm runs on to the descender
    v = G['v']
    vx0, _, vx1, _ = v.bounds
    vw = vx1 - vx0
    p0, p1 = (vx1 - R2 * 1.1, XH - R2), (vx0 + vw * 0.12, DESC + R2)     # the right arm, to the descender
    t = (R2 - p0[1]) / (p1[1] - p0[1])
    meet = (p0[0] + t * (p1[0] - p0[0]), R2)                            # where the left arm meets it
    left = stroke([(vx0 + R2 * 1.1, XH - R2), meet, (2 * meet[0] - vx0, 2 * R2 - XH)], (True, False))
    # keep the left arm only on its own side of the right arm's centre line
    side = Polygon([p0, p1, (p1[0] - 2000, p1[1]), (p0[0] - 2000, p0[1])])
    G['y'] = unary_union([left.intersection(side), stroke([p0, p1])])
    return G

ROUND, STRAIGHT, DIAG = 0.45 * SW, 0.6 * SW, 0.25 * SW
SIDES = {  # side bearings: straight, round or diagonal sides
    'a': (ROUND, STRAIGHT), 'b': (STRAIGHT, ROUND), 'c': (ROUND, ROUND), 'd': (ROUND, STRAIGHT), 'e': (ROUND, ROUND),
    'f': (STRAIGHT, DIAG), 'g': (ROUND, STRAIGHT), 'h': (STRAIGHT, STRAIGHT), 'i': (STRAIGHT, STRAIGHT),
    'j': (DIAG, STRAIGHT), 'k': (STRAIGHT, DIAG), 'l': (STRAIGHT, STRAIGHT), 'm': (STRAIGHT, STRAIGHT),
    'n': (STRAIGHT, STRAIGHT), 'o': (ROUND, ROUND), 'p': (STRAIGHT, ROUND), 'q': (ROUND, STRAIGHT),
    'r': (STRAIGHT, DIAG), 's': (ROUND, ROUND), 't': (DIAG, DIAG), 'u': (STRAIGHT, STRAIGHT), 'v': (DIAG, DIAG),
    'w': (DIAG, DIAG), 'x': (DIAG, DIAG), 'y': (DIAG, DIAG), 'z': (DIAG, DIAG)}

def write_glyph(font, name, geom):
    geom = geom.buffer(0)
    x0, _, x1, _ = geom.bounds
    lsb, rsb = SIDES[name]
    geom = affinity.translate(geom, lsb - x0, 0)
    pen = TTGlyphPen(None)
    for p in (geom.geoms if isinstance(geom, MultiPolygon) else [geom]):
        p = orient(p.simplify(0.8), sign=-1.0)
        for ring in [p.exterior, *p.interiors]:
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(pts[0])
            for q in pts[1:]: pen.lineTo(q)
            pen.closePath()
    font['glyf'][name] = pen.glyph()
    font['hmtx'][name] = (round(lsb + (x1 - x0) + rsb), round(lsb))

def main():
    f = TTFont(SRC)
    gs = f.getGlyphSet()
    G = build(gs)
    for ch, g in G.items():
        write_glyph(f, ch, g)
    for t in ('GPOS', 'kern'):     # the source's kerning is for its own lower case
        if t in f: del f[t]
    for rec in f['name'].names:
        if rec.nameID in (1, 3, 4, 6, 16):
            s = rec.toUnicode()
            rec.string = s.replace('Highway 61 Revisited', 'Highway D Lower Proto').replace('Highway61Revisited', 'HighwayDLowerProto')
    f.save(OUT)
    print('wrote', OUT)

if __name__ == '__main__':
    main()
