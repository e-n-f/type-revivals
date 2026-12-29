"""Letters and figures levelled on their lines.

A typewriter revival traced from few prints of each character inherits each print's place on its line, a few
units high or low; set together, the characters make a wavy line. level() moves each letter and figure up or
down, by its bottom's and top's distances from their classes' lines: a flat foot's from the line of the font's
flat feet (their median, or base), a round or pointed bottom's or a top's from the median of its class.
"""
import numpy as np
from fontTools.pens.boundsPen import BoundsPen
from fontio import draw

# Classes of edges
BOTTOMS = {'flat': 'ABDEFHIKLMNPRTXYZfhiklmnrxz1247', 'round': 'CGOSUabcdeostu035689', 'point': 'VWvw'}
TOPS = {'cap': 'BDEFHIJKLMNPRTUVWXYZ', 'capround': 'CGOQS', 'x': 'uvwxyz', 'shoulder': 'mnpqr',
        'xround': 'aceogs', 'asc': 'bdhkl', 'fig': '57', 'figround': '023689'}
# A face with old-style figures (its 3 5 7 9 hanging below the line, by their median more than OLDSTYLE units)
# measures the figures that descend in old style against one another, not against the baseline
OLD_BOTTOMS = {'desc': '34579'}
OLD_TOPS = {'desc': '3579', 'figround': '0268'}
OLDSTYLE = 25
DISAGREE, TAIL, FLOAT = 25, 40, 10   # font units (of a 1000-unit em)


def classes(edges, old, small_caps):
    """{class: characters}: with old-style figures, theirs; with small capitals for a lower case, each lower-case
    letter in its capital's class, a class of the small capitals"""
    out = {k: v for k, v in edges.items()}
    if old:
        figs = ''.join(old.values())
        out = {k: ''.join(c for c in v if c not in figs) for k, v in out.items()}
        out.update({'old' + k: v for k, v in old.items()})
    if small_caps:
        out = {k: ''.join(c for c in v if not c.islower()) for k, v in out.items()}
        out.update({k + '-sc': ''.join(c.lower() for c in v if c.isupper()) for k, v in edges.items()})
    return out


def moves(box, base=None, small_caps=False):
    """each BOTTOMS' and TOPS' character's move up, from box(ch): its ink's (bottom, top), y up, or None"""
    if base is None:
        feet = [box(c)[0] for c in BOTTOMS['flat'] if box(c) and c.isupper()]
        base = float(np.median(feet)) if feet else 0.0
    desc = [box(c)[0] for c in '3579' if box(c)]
    old = bool(desc) and float(np.median(desc)) < base - OLDSTYLE
    bottoms = classes(BOTTOMS, OLD_BOTTOMS if old else None, small_caps)
    tops = classes(TOPS, OLD_TOPS if old else None, small_caps)
    errs = {}                                  # {char: {'b': its bottom's error, 't': its top's}}
    for edges, i, k in ((bottoms, 0, 'b'), (tops, 1, 't')):
        for cls, chars in edges.items():
            at = {c: box(c)[i] for c in chars if box(c)}
            ref = base if cls == 'flat' else float(np.median(list(at.values()))) if at else 0
            for c, v in at.items(): errs.setdefault(c, {})[k] = v - ref
    flats, point = set(bottoms['flat']), set(BOTTOMS['point'])
    def move(c, e):
        b, t = e.get('b'), e.get('t')
        # a pointed bottom is a thin, smudged vertex: a V W v w follows its flat top serifs, where it has them,
        # unless that would leave its point floating above the others (a print too small: then as any other)
        if c in point and t is not None and abs(t) <= TAIL and (b is None or b - t <= FLOAT): return -t
        # a bottom and top that agree: the whole print sat high or low, however far
        if b is not None and t is not None and abs(b - t) <= DISAGREE: return -b if c in flats else -(b + t) / 2
        # edges that disagree, or one alone: an edge more than TAIL from its class's line is the design's, not
        # the print's (Selectric PS Modern's 9 hangs below the other figures, its 6 rises over them), and isn't
        # followed; of two that are near, the bottom is, where the eye sees the line
        if b is not None and abs(b) <= TAIL: return -b
        if t is not None and abs(t) <= TAIL: return -t
        return 0.0
    return {c: move(c, e) for c, e in errs.items()}


def level(glyphs, gname, base=None, small_caps=False):
    """BOTTOMS' and TOPS' characters in glyphs ({glyph name: contours}) moved up or down to their classes'
    lines, a flat foot to base (by default the median of the flat feet); returns each one's move"""
    def box(ch):
        n = gname(ch)
        if n not in glyphs or not glyphs[n]: return None
        bp = BoundsPen(None); draw(bp, glyphs[n]); return bp.bounds[1], bp.bounds[3]
    moved = moves(box, base, small_caps)
    for c, dy in moved.items():
        n = gname(c)
        glyphs[n] = [[(s[0],) + tuple((q[0], q[1] + dy) for q in s[1:]) for s in cn] for cn in glyphs[n]]
    return moved
