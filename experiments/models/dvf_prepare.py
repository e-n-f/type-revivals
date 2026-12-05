"""Turn a font into one DeepVecFont-v2 test example, without FontForge.

    python3 dvf_prepare.py <DVF_REPO> <font.ttf> <out_dir> [--slots NAME=GLYPH ...]

DeepVecFont-v2's own pipeline opens each glyph in FontForge, pastes it into a new font and reads the SFD
SplineSet back. This writes the same SplineSet text straight from fontTools (cubic, quadratics raised
exactly), and then runs the repository's own svg_utils (normalisation, canonical ordering, vectorising)
and relaxation, so the arrays match what the released checkpoint was trained on.

The model takes A-Z a-z (52 slots). A slot whose glyph is missing, or longer than the model's 50 commands,
gets a placeholder; only the reference slots chosen at test time feed the generator, so placeholders
matter only to the 'ground truth' row of the output. --slots puts another glyph in a slot (e.g. to keep
Orator's small capitals out of the lower-case slots, leave them as placeholders with a=-).
"""
import argparse, os, sys
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from PIL import Image, ImageDraw, ImageFont

CHARSET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
IMG = 64
VWIDTH = 1000          # FontForge's default em for the new font the glyph is pasted into

class SplineSetPen(BasePen):
    """Writes FontForge SplineSet lines: 'x y m 0', 'x y l 0', 'x1 y1 x2 y2 x y c 0'."""
    def __init__(self, gs):
        super().__init__(gs); self.lines = []; self.start = None; self.cur = None
    def _moveTo(self, p):
        self.lines.append(f'{p[0]:g} {p[1]:g} m 0'); self.start = self.cur = p
    def _lineTo(self, p):
        self.lines.append(f'{p[0]:g} {p[1]:g} l 0'); self.cur = p
    def _curveToOne(self, a, b, c):
        self.lines.append(f'{a[0]:g} {a[1]:g} {b[0]:g} {b[1]:g} {c[0]:g} {c[1]:g} c 0'); self.cur = c
    def _qCurveToOne(self, a, b):
        p0 = self.cur   # raise the quadratic to a cubic exactly
        c1 = (p0[0] + 2 / 3 * (a[0] - p0[0]), p0[1] + 2 / 3 * (a[1] - p0[1]))
        c2 = (b[0] + 2 / 3 * (a[0] - b[0]), b[1] + 2 / 3 * (a[1] - b[1]))
        self._curveToOne(c1, c2, b)
    def _closePath(self):
        if self.cur != self.start:   # FontForge closes a contour by returning to its first point
            self._lineTo(self.start)
    _endPath = _closePath

def sfd_for(gs, name):
    pen = SplineSetPen(gs)
    gs[name].draw(pen)
    return 'SplineSet\n' + '\n'.join(pen.lines) + '\nEndSplineSet\n'

# ---- refitting outlines that are too long for the model ----------------------------------------------
class FlatPen(BasePen):
    """Contours as dense point lists."""
    def __init__(self, gs):
        super().__init__(gs); self.contours = []; self.cur = []
    def _moveTo(self, p): self.cur = [p]
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]
        for i in range(1, 13):
            t = i / 12; u = 1 - t
            self.cur.append((u**3*p0[0] + 3*u*u*t*a[0] + 3*u*t*t*b[0] + t**3*c[0],
                             u**3*p0[1] + 3*u*u*t*a[1] + 3*u*t*t*b[1] + t**3*c[1]))
    def _qCurveToOne(self, a, b):
        p0 = self.cur[-1]
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            self.cur.append((u*u*p0[0] + 2*u*t*a[0] + t*t*b[0], u*u*p0[1] + 2*u*t*a[1] + t*t*b[1]))
    def _closePath(self):
        if len(self.cur) > 2: self.contours.append(self.cur)
        self.cur = []
    _endPath = _closePath

def _bez(c, t):
    u = 1 - t
    return u**3 * c[0] + 3 * u * u * t * c[1] + 3 * u * t * t * c[2] + t**3 * c[3]

def _fit_one(P, t, tan0, tan1):
    """Least-squares cubic through P (Schneider), end tangents fixed."""
    A0 = np.outer(3 * (1 - t) ** 2 * t, tan0); A1 = np.outer(3 * (1 - t) * t * t, tan1)
    C = np.array([[np.sum(A0 * A0), np.sum(A0 * A1)], [np.sum(A0 * A1), np.sum(A1 * A1)]])
    base = np.outer((1 - t) ** 3 + 3 * (1 - t) ** 2 * t, P[0]) + np.outer(3 * (1 - t) * t * t + t ** 3, P[-1])
    X = np.array([np.sum(A0 * (P - base)), np.sum(A1 * (P - base))])
    seg = np.linalg.norm(P[-1] - P[0])
    try:
        a0, a1 = np.linalg.solve(C, X)
    except np.linalg.LinAlgError:
        a0 = a1 = seg / 3
    if a0 < 1e-6 * seg or a1 < 1e-6 * seg:
        a0 = a1 = seg / 3
    return np.array([P[0], P[0] + tan0 * a0, P[-1] + tan1 * a1, P[-1]])

def _fit(P, tol, tan0=None, tan1=None):
    """Cubics fitting the run P within tol, splitting at the worst point."""
    if len(P) < 3 or np.linalg.norm(P[-1] - P[0]) < 1e-9:
        return [np.array([P[0], P[0] + (P[-1] - P[0]) / 3, P[0] + 2 * (P[-1] - P[0]) / 3, P[-1]])]
    unit = lambda v: v / (np.linalg.norm(v) or 1)
    tan0 = unit(P[1] - P[0]) if tan0 is None else tan0
    tan1 = unit(P[-2] - P[-1]) if tan1 is None else tan1
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = d / d[-1]
    c = _fit_one(P, t, tan0, tan1)
    err = np.linalg.norm(np.array([_bez(c, x) for x in t]) - P, axis=1)
    i = int(np.argmax(err))
    if err[i] <= tol or len(P) < 5:
        return [c]
    i = min(max(i, 2), len(P) - 3)
    tm = unit(P[i - 1] - P[i + 1])
    return _fit(P[:i + 1], tol, tan0, tm) + _fit(P[i:], tol, -tm, tan1)

def refit(gs, name, tol):
    """The glyph's contours refitted with cubics, split at corners (turns over 35 degrees)."""
    pen = FlatPen(gs); gs[name].draw(pen)
    lines = []
    for pts in pen.contours:
        P = np.array(pts, float)
        keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 0.5]; P = P[keep]
        if np.linalg.norm(P[-1] - P[0]) < 0.5: P = P[:-1]
        n = len(P)
        def turn(i):
            a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]
            na, nb = np.linalg.norm(a), np.linalg.norm(b)
            return 0 if not na or not nb else np.degrees(np.arccos(np.clip(a @ b / na / nb, -1, 1)))
        corners = [i for i in range(n) if turn(i) > 35]
        # also split at the extremes, the natural on-curve points, so that no run is closed on itself
        ext = {int(np.argmin(P[:, 0])), int(np.argmax(P[:, 0])), int(np.argmin(P[:, 1])), int(np.argmax(P[:, 1]))}
        corners = sorted(set(corners) | {e for e in ext if all(min(abs(e - c), n - abs(e - c)) > 3 for c in corners)})
        lines.append(f'{P[corners[0]][0]:g} {P[corners[0]][1]:g} m 0')
        for k, ci in enumerate(corners):
            cj = corners[(k + 1) % len(corners)]
            run = np.array([P[(ci + m) % n] for m in range(((cj - ci) % n or n) + 1)])
            v, w = run[-1] - run[0], run - run[0]
            straight = np.max(np.abs(v[0] * w[:, 1] - v[1] * w[:, 0]) /
                              (np.linalg.norm(run[-1] - run[0]) or 1)) <= tol
            if straight:
                lines.append(f'{run[-1][0]:g} {run[-1][1]:g} l 0')
            else:
                for c in _fit(run, tol):
                    lines.append(' '.join(f'{v:g}' for v in np.round(c[1:], 2).ravel()) + ' c 0')
    return 'SplineSet\n' + '\n'.join(lines) + '\nEndSplineSet\n'

PLACEHOLDER = 'SplineSet\n200 0 m 0\n200 100 l 0\n300 100 l 0\n300 0 l 0\n200 0 l 0\nEndSplineSet\n'

def render(font_path, ch, width):
    """The glyph image as write_glyph_imgs.py makes it (getsize replaced for current Pillow)."""
    font = ImageFont.truetype(font_path, IMG, encoding='unic')
    norm = max(width, VWIDTH)
    add_x = abs(VWIDTH - width) / 2 * IMG / norm if VWIDTH > width else 0
    add_y = abs(VWIDTH - width) / 2 * IMG / norm if VWIDTH <= width else 0
    img = Image.fromarray(np.full((IMG, IMG), 255, np.uint8))
    ascent, _ = font.getmetrics()
    ImageDraw.Draw(img).text((add_x, add_y + IMG - ascent - int(IMG / 24.0 * 4.0 / 3.0)), ch, 0, font=font)
    return np.array(img)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dvf'); ap.add_argument('font'); ap.add_argument('out')
    ap.add_argument('--slots', nargs='*', default=[])
    o = ap.parse_args()
    sys.path.insert(0, os.path.join(o.dvf, 'data_utils'))
    import svg_utils
    f = TTFont(o.font); gs = f.getGlyphSet(); cmap = f.getBestCmap()
    override = dict(s.split('=') for s in o.slots)
    seqs, lens, classes, imgs, report = [], [], [], [], []
    for i, ch in enumerate(CHARSET):
        name = override.get(ch, cmap.get(ord(ch)))
        sfd, width, ok = PLACEHOLDER, 500, False
        if name and name != '-' and name in gs:
            sfd, width = sfd_for(gs, name), f['hmtx'][name][0]
        g = dict(uni=ord(ch), width=width, vwidth=VWIDTH, sfd=sfd, id=f'{i:02d}', binary_fp='0')
        path = svg_utils.convert_to_path(g)
        tol = 2.0
        while sfd != PLACEHOLDER and not svg_utils.is_valid_path(path) and tol < 80:
            sfd = refit(gs, name, tol)          # too long for the model: refit with fewer curves
            g['sfd'] = sfd; path = svg_utils.convert_to_path(g); tol *= 1.5
        if sfd != PLACEHOLDER and svg_utils.is_valid_path(path):
            ok = True
        else:
            g.update(sfd=PLACEHOLDER, width=500); path = svg_utils.convert_to_path(g)
        ex = svg_utils.create_example(path)
        seqs.append(ex['sequence']); lens.append(ex['seq_len']); classes.append(ex['class'])
        imgs.append(render(o.font, ch, width) if ok and override.get(ch, '') == '' else
                    np.full((IMG, IMG), 255, np.uint8) if not ok else render_glyph_name(o.font, f, name, width))
        report.append(f"{ch}:{len(path[0]) if path[0] else 0}{'' if ok else '(placeholder)'}{'' if tol == 2.0 or not ok else f'(refit {tol / 1.5:g})'}")
    # relax_rep.py: each command also carries its start point; then the auxiliary bezier points
    n_chars, max_len = 52, 51
    seq = np.array(seqs, np.float32).reshape(n_chars, max_len, 10)
    cmd, args = seq[:, :, :4], seq[:, :, 4:]
    relaxed = []
    for j in range(n_chars):
        new_args = []
        for k in range(int(lens[j][0])):
            cur = args[j][k]
            prev = args[j][k - 1] if k else cur
            start = cur[-2:] if np.argmax(cmd[j][k]) == 1 else prev[-2:]
            new_args.append(np.concatenate((start, cur)))
        while len(new_args) < max_len:
            new_args.append(np.zeros(8))
        relaxed.append(np.concatenate((cmd[j], np.array(new_args)), -1))
    relaxed = np.array(relaxed, np.float32)
    sys.path.insert(0, o.dvf)
    from data_utils.relax_rep import cal_aux_bezier_pts
    pts_aux = cal_aux_bezier_pts(relaxed.copy(), argparse.Namespace(n_chars=n_chars, max_len=max_len))
    d = os.path.join(o.out, 'eng', 'test', '0000')
    os.makedirs(d, exist_ok=True)
    np.save(os.path.join(d, 'sequence_relaxed.npy'), relaxed.reshape(n_chars, -1))
    np.save(os.path.join(d, 'pts_aux.npy'), pts_aux)
    np.save(os.path.join(d, 'seq_len.npy'), np.array(lens))
    np.save(os.path.join(d, 'class.npy'), np.array(classes))
    np.save(os.path.join(d, 'font_id.npy'), np.array('0'))
    np.save(os.path.join(d, f'rendered_{IMG}.npy'), np.array(imgs))
    print(' '.join(report))

def render_glyph_name(font_path, f, name, width):
    """Render a glyph that is not on its own character (a slot override) via a temporary cmap entry."""
    import tempfile
    t = TTFont(font_path)
    for tb in t['cmap'].tables:
        if tb.isUnicode(): tb.cmap[0xE000] = name
    with tempfile.NamedTemporaryFile(suffix='.ttf', delete=False) as fh:
        t.save(fh.name)
        return render(fh.name, chr(0xE000), width)

if __name__ == '__main__':
    main()
