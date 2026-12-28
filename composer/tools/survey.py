"""Find every specimen on the portfolio's pages: the rule under its heading, which a second rule follows about
440 pixels below (the character set between them). Prints, for each page, the left margin and the rules' rows.

    python3 tools/survey.py first last [scans folder]
"""
import os, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None


def specimens(path):
    g = np.asarray(Image.open(path).convert('L'), np.float32) / 255
    H, W = g.shape
    left = g[:, :W // 2] < 0.6
    long = left.sum(1) > 0.28 * W / 2
    rows = np.nonzero(long)[0]
    rules = []
    for r in rows:
        if rules and r - rules[-1][1] <= 3: rules[-1][1] = r
        else: rules.append([r, r])
    tops = [a for a, b in rules]
    out = []
    for t in tops:
        if any(400 <= u - t <= 470 for u in tops) and (not out or t - out[-1] > 1000):
            # the rule's thickness: a rule is thin; a line of bold type isn't
            if (rules[tops.index(t)][1] - t) <= 8:
                xs = np.nonzero(left[t])[0]
                out.append(int(t))
    xs = np.nonzero(left[out[0]])[0] if out else [0]
    return out, int(xs[0]) if len(xs) else 0


if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    folder = sys.argv[3] if len(sys.argv) > 3 else 'scans'
    for p in range(a, b + 1):
        f = [x for x in os.listdir(folder) if x.endswith(f'{p:04d}.jp2')][0]
        print(p, *specimens(os.path.join(folder, f)))
