"""Generate a plausible lower case for Selectric Orator (prototype, not a revival).

Letters the small capitals already are (c o s v w x z) are kept; the rest are stroked skeletons
at the small capitals' weight, on Orator's own x-height, cap height and stem positions.
"""
import math, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glyphpoly import glyph_poly
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import LineString, Polygon, box, MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity

SRC = os.path.join(HERE, '..', '..', 'selectric/fonts/ttf/SelectricOrator-Regular.ttf')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'OratorLowerProto.ttf')

SW = 80          # stroke width (small capitals' stems are 75-80)
XH = 684         # x-height: the small capitals' height
ASC = 960        # ascenders reach the cap height
DESC = -210      # short descenders: the line is only 1000 units
L, R = 100, 510  # stem centres for two-stemmed letters (small-cap n: 131, 477)
MID = 305
R2 = SW / 2

def stroke(pts, cap='round'):
    return LineString(pts).buffer(R2, cap_style=cap, join_style='round', quad_segs=12)

def arc(cx, cy, rx, ry, a0, a1, n=48, e=2.6):
    """Superellipse arc (Orator's bowls are squarish), angles in degrees, counter-clockwise."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(a), math.sin(a)
        pts.append((cx + rx * math.copysign(abs(c) ** (2 / e), c),
                    cy + ry * math.copysign(abs(s) ** (2 / e), s)))
    return pts

def bowl(x0, x1, y0=0, y1=XH):
    """A closed monoline bowl whose outer edges touch x0..x1, y0..y1."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2 - R2, (y1 - y0) / 2 - R2
    pts = arc(cx, cy, rx, ry, 0, 360, 96)
    return Polygon(pts).buffer(R2, quad_segs=12).difference(Polygon(pts).buffer(-R2, quad_segs=12))

def arch(x0, x1, top=XH, spring=XH - 240):
    """An n-arch: from the left stem at `spring`, over the top, down the right side to `spring`."""
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
    ry = top - R2 - spring
    return stroke(arc(cx, spring, rx, ry, 180, 0, 48)[::-1][::-1])

def serif_i(x, top, bottom=0):
    """Stem with a left top serif and a foot bar, like Orator's I."""
    return unary_union([stroke([(x, top - R2), (x, bottom + R2)], 'flat'),
                        stroke([(x - 110, top - R2), (x, top - R2)]),
                        stroke([(x - 130, bottom + R2), (x + 130, bottom + R2)])])

def dot(x, y=XH + 150):
    return Polygon(arc(x, y, 48, 52, 0, 360, 48))

G = {}
# Two-stemmed and bowled letters
G['n'] = unary_union([stroke([(L, XH), (L, R2)], 'flat'), stroke([(L, XH - R2), (L, R2)]),
                      arch(L, R), stroke([(R, XH - 240), (R, R2)])])
G['h'] = unary_union([stroke([(L, ASC - R2), (L, R2)]), arch(L, R), stroke([(R, XH - 240), (R, R2)])])
G['u'] = affinity.rotate(G['n'], 180, origin=((L + R) / 2, XH / 2))
G['m'] = unary_union([stroke([(75, XH - R2), (75, R2)]), arch(75, 305, spring=XH - 220),
                      arch(305, 535, spring=XH - 220),
                      stroke([(305, XH - 220), (305, R2)]), stroke([(535, XH - 220), (535, R2)])])
G['r'] = unary_union([stroke([(140, XH - R2), (140, R2)]),
                      stroke(arc(350, XH - 230, 210, 230 - R2, 180, 90, 30) + [(470, XH - R2 - 10), (520, XH - 120)])])

BX0, BX1 = 60, 470    # bowl for d q a g (stem on the right)
G['d'] = unary_union([bowl(BX0, R + R2), stroke([(R, ASC - R2), (R, R2)])])
G['q'] = unary_union([bowl(BX0, R + R2), stroke([(R, XH - R2), (R, DESC + R2)])])
G['b'] = affinity.scale(G['d'], -1, 1, origin=(305, 0))
G['p'] = affinity.scale(G['q'], -1, 1, origin=(305, 0))
G['g'] = unary_union([bowl(BX0, R + R2), stroke([(R, XH - R2), (R, DESC + 140)]),
                      stroke(arc(R - 190, DESC + 140, 190, 140 - R2, 0, -150, 30))])

# a: two-storey. Top arc into the right stem, bowl in the lower half.
G['a'] = unary_union([
    stroke(arc(300, XH - 220, 210, 220 - R2, 150, 0, 30) + [(510, R2)]),
    bowl(70, R + R2, 0, 400),
])
# e: the bowl, opened at lower right, with a bar
ring = bowl(65, 540)
cut = Polygon([(305, 300), (700, 300), (700, 120), (305, 120)])
G['e'] = unary_union([ring.difference(cut), stroke([(65 + R2, 330), (540 - R2, 330)], 'flat')])
# keep a rounded end where the bowl was cut
# i j l t f k y
G['i'] = unary_union([serif_i(330, XH), dot(320)])
G['l'] = serif_i(330, ASC)
G['j'] = unary_union([stroke([(220, XH - R2), (380, XH - R2)]), stroke([(380, XH - R2), (380, DESC + 160)]),
                      stroke(arc(230, DESC + 160, 150, 160 - R2, 0, -170, 30)), dot(370)])
G['t'] = unary_union([stroke([(250, XH + 170), (250, 160)]),
                      stroke(arc(400, 160, 150, 160 - R2, 180, 290, 24)),
                      stroke([(90, XH - R2), (470, XH - R2)])])
G['f'] = unary_union([stroke([(250, R2), (250, ASC - 180)]),
                      stroke(arc(400, ASC - 180, 150, 180 - R2, 180, 30, 24)),
                      stroke([(100, XH - R2), (450, XH - R2)])])
G['k'] = unary_union([stroke([(L + 20, ASC - R2), (L + 20, R2)]),
                      stroke([(510, XH - R2), (L + 40, 260)]), stroke([(250, 360), (520, R2)])])
G['y'] = unary_union([stroke([(80, XH - R2), (305, 40)]),
                      stroke([(530, XH - R2), (200, DESC + R2)])])

KEEP = 'cosvwxz'   # the small capitals already are these letters

def write_glyph(font, name, geom):
    pen = TTGlyphPen(None)
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    for p in polys:
        p = orient(p.simplify(1.5), sign=-1.0)   # TrueType: outer contours clockwise
        for ring in [p.exterior, *p.interiors]:
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(pts[0])
            for q in pts[1:]: pen.lineTo(q)
            pen.closePath()
    font['glyf'][name] = pen.glyph()
    lsb = round(geom.bounds[0])
    font['hmtx'][name] = (600, lsb)

if __name__ == '__main__':
    f = TTFont(SRC)
    for ch, geom in G.items():
        assert ch not in KEEP
        write_glyph(f, ch, geom.buffer(0))
    names = f['name']
    for rec in names.names:
        if rec.nameID in (1, 3, 4, 6, 16):
            s = rec.toUnicode()
            rec.string = s.replace('Selectric Orator', 'Orator Lower Proto').replace('SelectricOrator', 'OratorLowerProto')
    f.save(OUT)
    print('wrote', OUT, 'built:', ''.join(sorted(G)), 'kept:', KEEP)
