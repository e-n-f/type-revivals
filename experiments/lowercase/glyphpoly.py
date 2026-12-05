from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
class FlatPen(BasePen):
    def __init__(s, gs): super().__init__(gs); s.contours=[]; s.cur=[]
    def _moveTo(s,p): s.cur=[p]
    def _lineTo(s,p): s.cur.append(p)
    def _curveToOne(s,a,b,c):
        p0=s.cur[-1]
        for i in range(1,9):
            t=i/8; u=1-t
            s.cur.append((u**3*p0[0]+3*u*u*t*a[0]+3*u*t*t*b[0]+t**3*c[0], u**3*p0[1]+3*u*u*t*a[1]+3*u*t*t*b[1]+t**3*c[1]))
    def _qCurveToOne(s,a,b):
        p0=s.cur[-1]
        for i in range(1,7):
            t=i/6; u=1-t
            s.cur.append((u*u*p0[0]+2*u*t*a[0]+t*t*b[0], u*u*p0[1]+2*u*t*a[1]+t*t*b[1]))
    def _closePath(s):
        if len(s.cur)>2: s.contours.append(s.cur)
        s.cur=[]
    _endPath=_closePath
def glyph_poly(gs, name):
    p=FlatPen(gs); gs[name].draw(p)
    # even-odd style: xor contours
    g=None
    for c in p.contours:
        pg=Polygon(c).buffer(0)
        g=pg if g is None else g.symmetric_difference(pg)
    return g
