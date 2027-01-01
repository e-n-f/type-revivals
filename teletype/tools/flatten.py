"""Flatten a photograph of a Teletype's printout into a scan the reader can use.

The photograph (scans/asr33-photo.jpg) is of the paper curving over the platen, taken from above and in front:
its lines bow, its letters lean (more toward its left), its characters shrink with distance, and its lines are
squashed the more the further up the paper they are.  Each line given (its x range and its middle, in the
photograph's pixels, and its text) is cut out; its ink's middle followed along it and set straight; its lean,
measured along it, taken out; the line scaled so that its characters are 60 px apart (from its ink's extent and
its text's length), and stretched up and down so that its capitals are as tall as Dr. Dobb's Journal's flat
printout's at that pitch.  Then the lines are stacked 100 px apart, a block for each in tools/sources.py.

    python3 tools/flatten.py scans/asr33-photo.jpg scans/asr33-photo-flat.png
"""
import sys, numpy as np, cv2

PITCH, LEAD = 60, 100
CAP = 61         # a capital's height at that pitch, in Dr. Dobb's Journal's flat printout
NEAREST = 1.6    # the most a line is stretched up and down: further lines are left out

def flat_line(g, x0, x1, yc, h, n, fy=None):
    """the line's strip, straightened, upright and scaled: (image, ink 0..1)"""
    pad = 40
    s = g[max(0, yc - h - pad):yc + h + pad, max(0, x0 - pad):x1 + pad].astype(np.float32)
    bg = cv2.medianBlur(s.astype(np.uint8), 51).astype(np.float32)
    ink = np.clip((bg - s - 18) / 80.0, 0, 1)     # (the paper's grain, below 18 levels, is not ink)
    H, W = ink.shape; mid = H // 2
    # the ink's middle, along the line, in chunks of 120 px: a quadratic through them
    xs, ys = [], []
    for a in range(pad, W - pad, 120):
        band = ink[mid - h:mid + h, a:a + 120]
        prof = band.sum(1)
        if prof.sum() > 20: xs.append(a + 60); ys.append(mid - h + float((prof * np.arange(len(prof))).sum() / prof.sum()))
    c = np.polyfit(xs, ys, 2 if len(xs) >= 5 else 1)
    yy = np.polyval(c, np.arange(W)) - mid
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    ink = cv2.remap(ink, mx, my + yy[None, :].astype(np.float32), cv2.INTER_LINEAR)
    # the lean, which grows toward the photograph's left: in windows of 400 px, the shear that makes the
    # columns' ink sharpest; then a straight line through them, the lean at each column
    def sheared(a, img=None):
        img = ink if img is None else img
        M = np.float32([[1, np.tan(np.radians(a)), -np.tan(np.radians(a)) * mid], [0, 1, 0]])
        return cv2.warpAffine(img, M, (img.shape[1], H), flags=cv2.INTER_LINEAR)
    cs, ls, ws = [], [], []
    for a in range(pad, W - pad, 400):
        win = ink[:, max(0, a - 60):a + 460]
        if win[mid - h:mid + h].sum() < 50: continue
        l = max(np.arange(-25, 25.5, 0.5), key=lambda t: float((sheared(t, win)[mid - h:mid + h].sum(0) ** 2).sum()))
        cs.append(a + 200); ls.append(l); ws.append(float(win.sum()))
    k = np.polyfit(cs, ls, 1, w=np.sqrt(ws)) if len(cs) >= 3 else np.array([0.0, float(np.average(ls, weights=ws))])
    lean = np.tan(np.radians(np.polyval(k, np.arange(W)))).astype(np.float32)
    ink = cv2.remap(ink, mx - lean[None, :] * (my - mid), my, cv2.INTER_LINEAR)[mid - h:mid + h]   # (warpAffine's shear, inverted)
    best = float(np.polyval(k, W / 2))
    # the scale: its ink's extent over its text's length
    cols = np.nonzero(ink.sum(0) > 0.5)[0]
    pitch = (cols[-1] - cols[0]) / (n - 0.35)
    f = PITCH / pitch
    ink = cv2.resize(ink, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    # the height: the photograph sees the paper slantwise, the more so the further up it (a capital 31 px tall
    # at the top, 58 at the bottom, at the same pitch): each line stretched up and down to a flat capital's
    # (or as given, for a line of signs shorter than a capital)
    if fy is None: p = ink.sum(1); r = np.nonzero(p > 0.3 * p.max())[0]; fy = CAP / (r[-1] - r[0] + 1)
    ink = cv2.resize(ink, (ink.shape[1], int(round(ink.shape[0] * fy))), interpolation=cv2.INTER_CUBIC)
    cols = np.nonzero(ink.sum(0) > 0.5)[0]
    return np.clip(ink[:, max(0, cols[0] - 30):cols[-1] + 30], 0, 1), best, pitch, fy

# (x0, x1, middle, half-height, text): the photograph's lines, but the dashes, the line half behind the paper bail, and the lines furthest up the paper (commented
# out: they would be stretched more than NEAREST); the line below the bail cut close
LINES = [
    # (710, 1310, 50, 20, 'SAVE? ([Y]/N) Y'),
    # (690, 1590, 90, 20, 'QUIT EDITOR? ([Y]/N) Y'),
    # (a long line leans more at its left than at its right: cut in two)
    # (670, 1962, 124, 20, '[V]IEW MESSAGE, [P]OST MESSAGE,'),
    # (1992, 3420, 124, 20, '[S]UBJECT, [A]BANDON, OR [E]DIT: P'),
    # (680, 1740, 204, 24, 'THERE IS 1 UNREAD MESSAGE'),
    # (690, 1470, 292, 24, 'LEVEL 29 MAIN MENU'),
    (624, 1460, 340, 24, 'READ [N]EW MESSAGES'),
    (1920, 2220, 340, 24, '[G]AMES'),
    (610, 1456, 388, 24, 'READ [A]LL MESSAGES'),
    (1910, 2760, 392, 24, 'E[X]TERNAL SERVICES'),
    (594, 1270, 440, 26, 'READ MESSAGE [#]'),
    (1910, 2950, 446, 26, 'EDIT ACCOUNT [S]ETTINGS'),
    (586, 1304, 496, 26, '[P]OST A MESSAGE'),
    (1904, 2310, 498, 26, 'LOG [O]FF'),
    (570, 1810, 556, 28, '[M]ARK ALL MESSAGES AS READ'),
    (494, 1475, 685, 30, 'SELECT: [NA#PMGXSO] N'),
    # (70 bars in pairs, 60 px apart once flattened; stretched as the lines above and below it, between)
    (480, 2210, 757, 22, '=' * 35, 1.22),
    (453, 1065, 894, 32, 'MESSAGE #2906'),
    (448, 1981, 964, 32, 'SUBJECT:    BBS WEEK FROM ASR33!'),
    (442, 1253, 1041, 32, 'FROM:       ASR33'),
    (442, 1937, 1117, 32, 'DATE:       2019-02-16 12:58:56'),
    (440, 2131, 1197, 34, 'CONNECTION: ASCII TELNET AT 110 BPS'),
    (448, 3850, 1366, 34, 'HI FOLKS, JOINING HERE FROM THE TELETYPE MODEL 33 CONNECTED AT 110 BAD'),
    (470, 2509, 1518, 26, '(AFTER A WHILE)! /U/INGUZ ON REDDIT, AMA ;)'),
    # (500, 1133, 1643, 34, 'SELECT: [PRUQ]'),     (faint, and where the paper falls away below the bail)
]

if __name__ == '__main__':
    g = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
    rows = []
    for x0, x1, yc, h, text, *fy in LINES:
        ink, lean, pitch, fy = flat_line(g, x0, x1, yc, h, len(text), *fy)
        print(f'{text[:30]:30s} lean {lean:+5.1f} deg, pitch {pitch:5.1f} px, stretched {fy:.2f}')
        rows.append(ink)
    W = max(r.shape[1] for r in rows) + 60
    out = np.zeros((LEAD * (len(rows) + 1), W), np.float32)
    for i, r in enumerate(rows):
        y = LEAD * (i + 1) - r.shape[0] // 2 - 10
        h = min(r.shape[0], out.shape[0] - y)
        out[y:y + h, 30:30 + r.shape[1]] = np.maximum(out[y:y + h, 30:30 + r.shape[1]], r[:h])
    cv2.imwrite(sys.argv[2], (255 - out * 220).astype(np.uint8))
