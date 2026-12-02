"""How far each of the Bauer cards' letters differs from Wagner's, in font units.

    python3 tools/compare_bg.py      ->  build/compare-bg-<Style>.png and a list, most different first

Each pair is aligned by phase correlation; the score is the share of ink the two do not have in common
(1 - intersection / union of the 50% ink).  Printing alone (ink spread, scan noise) gives 0.05-0.10.
"""
import sys, os, pickle, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from sheets import STYLES
ROOT = os.path.join(os.path.dirname(__file__), '..'); BUILD = os.path.join(ROOT, 'build')

def canvas(r, W=900, H=1300):
    """the raster on a fixed canvas: x = 0 at its left ink edge + 100, baseline at row 1000"""
    ink = r['ink'].astype(np.float32)
    cols = np.nonzero((ink > 0.5).any(0))[0]
    M = np.float32([[1, 0, 100 - cols[0]], [0, 1, 1000 - r['top']]])
    return cv2.warpAffine(ink, M, (W, H), flags=cv2.INTER_LINEAR)

def compare(style):
    W = pickle.load(open(os.path.join(BUILD, f'raster-{style}.pkl'), 'rb'))['glyphs']
    B = pickle.load(open(os.path.join(BUILD, f'raster-BG-{style}.pkl'), 'rb'))['glyphs']
    win = cv2.createHanningWindow((900, 1300), cv2.CV_32F)
    out = []
    for n in sorted(B):
        if not n.endswith('.bg'): continue
        a = canvas(W[n[:-3]]); b = canvas(B[n])
        (dx, dy), _ = cv2.phaseCorrelate(b, a, win)
        b = cv2.warpAffine(b, np.float32([[1, 0, dx], [0, 1, dy]]), (900, 1300))
        A, Bm = a > 0.5, b > 0.5
        out.append((1 - (A & Bm).sum() / (A | Bm).sum(), n[:-3], a, b))
    out.sort(key=lambda t: -t[0])
    print(style, ' '.join(f'{n}:{d:.2f}' for d, n, _, _ in out))
    tiles = []
    for d, n, a, b in out[:16]:
        rgb = np.ones((1300, 900, 3), np.float32)
        rgb[..., 1] -= 0.9 * b; rgb[..., 2] -= 0.9 * b      # Bauer red
        rgb[..., 0] -= 0.9 * a; rgb[..., 1] -= 0.9 * a      # Wagner blue
        tiles.append(cv2.resize(np.clip(rgb, 0, 1), (300, 433)))
    rows = [np.concatenate(tiles[i:i + 8], 1) for i in range(0, len(tiles), 8)]
    Image.fromarray((np.concatenate(rows, 0) * 255).astype(np.uint8)).save(os.path.join(BUILD, f'compare-bg-{style}.png'))

if __name__ == '__main__':
    for st in STYLES: compare(st)
