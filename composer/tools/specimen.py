"""Specimen images in specimen/: for each typeface,

    <typeface>.png          the first lines of its paragraph in each style, as the portfolio prints them (above)
                            and set in the font at the same size, on the same baselines (below)
    <typeface>-charset.png  each style's character set

    python3 tools/specimen.py [typeface code ...]
"""
import os, sys, pickle
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import read
from sources import FACES, INFO, TYPEFACES, CHARSET, COPPERPLATE

LABEL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ORDER = ['Light', 'Regular', 'Italic', 'Bold', 'Bold Italic']
LINES = 3


def path(face):
    family, style = 'Composer ' + INFO[face][1], INFO[face][2]
    return os.path.join(ROOT, 'fonts', 'otf', f'{family.replace(" ", "")}-{style.replace(" ", "")}.otf')


def faces(tf):
    return sorted([f for f in FACES if INFO[f][0] == tf], key=lambda f: ORDER.index(INFO[f][2]))


def compare(tf):
    L = ImageFont.truetype(LABEL, 26)
    rows = []
    for face in faces(tf):
        size, _, blocks = FACES[face]
        occ = pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb'))
        # the first of its paragraphs at its own size whose first lines were read
        for bi, (name, box, texts, bsize) in enumerate(blocks):
            if bsize != size or texts[0] in (CHARSET[0], COPPERPLATE[0]): continue
            bases = {}
            for o in occ:
                if o['block'] == bi and o['line'] // 1000 < LINES: bases.setdefault(o['line'] // 1000, []).append(o)
            if len(bases) == LINES: break
        x0, y0, x1, y1 = box
        base = [float(np.median([o['base'] for o in bases[i]])) - y0 for i in range(LINES)]
        pitch = base[1] - base[0]
        top, bot = int(base[0] - pitch * 0.85), int(base[-1] + pitch * 0.35)
        I = read.ink(name)[y0:y1, x0:x1]
        # the paragraph's left edge: its first line's first ink
        band = I[int(base[0] - 0.6 * pitch):int(base[0])] > 0.5
        left = int(np.nonzero(band.sum(0) >= 2)[0][0])
        scan = Image.fromarray((255 - 255 * I).astype(np.uint8)).crop((0, top, x1 - x0, bot))
        F = ImageFont.truetype(path(face), 600 * size / 72)
        im = Image.new('L', scan.size, 255); d = ImageDraw.Draw(im)
        u = json_units(face)
        for i, l in enumerate(texts[:LINES]):
            # the line's first character's side bearing: the pen is that far left of the ink
            d.text((left - u['left'][l[0]] * 600 / u['escapement'], base[i] - top), l, font=F, fill=0, anchor='ls')
        rows += [(f'{INFO[face][2]}: the portfolio', scan), (f'{INFO[face][2]}: the font', im)]
    W = max(r.width for _, r in rows) + 20
    out = Image.new('L', (W, sum(r.height + 40 for _, r in rows)), 255); d = ImageDraw.Draw(out); y = 0
    for lab, r in rows:
        d.text((10, y + 4), lab, font=L, fill=110); out.paste(r, (10, y + 36)); y += r.height + 40
    out.save(os.path.join(ROOT, 'specimen', f'{slug(tf)}.png'), optimize=True)


def json_units(face):
    import json
    return json.load(open(os.path.join(ROOT, 'build', f'units-{face}.json')))


def charset(tf):
    fs = faces(tf)
    cs = COPPERPLATE if tf == 'CG' else CHARSET
    cs = [''.join(c for c in l if ord(c) < 0xE000) for l in cs]
    im = Image.new('L', (3400, 580 * len(fs)), 255); d = ImageDraw.Draw(im)
    for j, face in enumerate(fs):
        F = ImageFont.truetype(path(face), 150)
        for i, l in enumerate(cs): d.text((20, 160 + i * 180 + j * 580), l, font=F, fill=0, anchor='ls')
    im.save(os.path.join(ROOT, 'specimen', f'{slug(tf)}-charset.png'), optimize=True)


def slug(tf):
    return TYPEFACES[tf][0].lower().replace(' ', '-')


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'specimen'), exist_ok=True)
    for tf in [a for a in sys.argv[1:] if a in TYPEFACES] or list(TYPEFACES):
        compare(tf); charset(tf)
        print('wrote', slug(tf))
