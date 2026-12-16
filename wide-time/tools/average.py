"""Average every roman occurrence of each letter, in font units, aligned by phase correlation.

    python3 tools/average.py  ->  build/avg.pkl  {glyph: dict(ink (1 unit/px, top YT, left X0), n)}, build/scale.pkl

The screenshots' scale: the flat-topped capitals' height is the cap height (CAPH, as in Metal Time).  Each
occurrence goes on a canvas by its ink's left edge (x = 0) and the line's baseline (y = 0), 2 units per px;
all are aligned to the most typical one, then again to their mean, and the mean is put back where the
occurrences stood on average."""
import os, sys, pickle, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from extract import BUILD

CAPH = 662
STEP = 2.0
X0, X1, YT, YB = -150, 1500, 1000, -350


def scale(occ):
    hs = [o['y1'] - o['y0'] for o in occ if o['ch'] in 'TIHEBDR' and not o['italic']]
    return CAPH / float(np.median(hs))


def place(o, upp):
    ink = o['ink'].astype(np.float32) / 255
    k = upp / STEP; W = int((X1 - X0) / STEP); H = int((YT - YB) / STEP)
    xcol0 = (o['X0'] - o['x0']) * upp          # the crop's first column, from the ink's left edge
    yrow0 = (o['base'] - o['Y0']) * upp        # its first row, above the baseline
    M = np.float32([[k, 0, (xcol0 - X0) / STEP], [0, k, (YT - yrow0) / STEP]])
    return cv2.warpAffine(ink, M, (W, H), flags=cv2.INTER_CUBIC)


def shift(a, b):
    """translation taking b onto a"""
    (dx, dy), r = cv2.phaseCorrelate(a, b, cv2.createHanningWindow(a.shape[::-1], cv2.CV_32F))
    return dx, dy, r


def move(im, dx, dy):
    return cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), im.shape[::-1], flags=cv2.INTER_LINEAR)


def average(samples):
    if len(samples) == 1: return samples[0], 1
    mean = np.mean(samples, 0)
    ref = samples[int(np.argmax([float((s * mean).sum() / (np.linalg.norm(s) * np.linalg.norm(mean) + 1e-9))
                                 for s in samples]))]
    tgt = ref
    for it in range(2):
        al = []; sh = []
        for s in samples:
            dx, dy, r = shift(tgt, s)
            if abs(dx) > 12 or abs(dy) > 12: continue
            al.append(move(s, dx, dy)); sh.append((dx, dy))
        tgt = np.mean(al, 0)
    # leave out the ones that don't look like the mean (misnamed or damaged)
    ncc = [float((a * tgt).sum() / (np.linalg.norm(a) * np.linalg.norm(tgt) + 1e-9)) for a in al]
    keep = [k for k, c in enumerate(ncc) if c > 0.8] or list(range(len(al)))
    # The alignment brings every sample to the reference's place; put the mean back where the samples stood on
    # average (their baselines and left edges), rather than where the reference alone did.
    mdx, mdy = np.mean([sh[k] for k in keep], 0)
    return move(np.mean([al[k] for k in keep], 0), -mdx, -mdy), len(keep)


def main():
    occ = pickle.load(open(os.path.join(BUILD, 'occ.pkl'), 'rb'))
    upp = scale(occ)
    print(f'{upp:.2f} units per px')
    by = {}
    for o in occ:
        if o['italic']: continue
        by.setdefault(o['ch'], []).append(o)
    out = {}
    for ch, L in sorted(by.items()):
        S = [place(o, upp) for o in L[:150]]
        a, n = average(S)
        a = cv2.resize(a, None, fx=STEP, fy=STEP, interpolation=cv2.INTER_CUBIC)
        out[ch] = dict(ink=np.clip(a, 0, 1).astype(np.float32), n=n, of=len(L))
        print(ch, n, 'of', len(L), flush=True)
    pickle.dump(out, open(os.path.join(BUILD, 'avg.pkl'), 'wb'))
    pickle.dump(dict(upp=upp), open(os.path.join(BUILD, 'scale.pkl'), 'wb'))


if __name__ == '__main__':
    main()
