"""Specimen images in specimen/.

    python3 tools/specimen.py

press-roman.png: the 11-point specimens' paragraph, three lines of each style, as the portfolio prints it
(above) and set in the font at the same size (below); press-roman-charset.png: each style's character set.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import read
from sources import PR11, CHARSET, FACES

LABEL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
STYLES = [('PressRoman', 'Regular'), ('PressRomanItalic', 'Italic'), ('PressRomanBold', 'Bold'),
          ('PressRomanBoldItalic', 'BoldItalic')]


def compare():
    L = ImageFont.truetype(LABEL, 26)
    rows = []
    for face, style in STYLES:
        name, (x0, y0, x1, y1), _ = FACES[face][2][1]          # the solid paragraph
        I = read.ink(name)[y0:y1, x0:x1]
        scan = Image.fromarray((255 - 255 * I).astype(np.uint8)).crop((0, 0, x1 - x0, 290))
        F = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'otf', f'ComposerPressRoman-{style}.otf'), 600 * 11 / 72)
        im = Image.new('L', scan.size, 255); d = ImageDraw.Draw(im)
        for i, l in enumerate(PR11[:3]): d.text((5, 76 + i * 92.6), l, font=F, fill=0, anchor='ls')
        rows += [(f'{style}: the portfolio', scan), (f'{style}: the font', im)]
    W = max(r.width for _, r in rows) + 20
    out = Image.new('L', (W, sum(r.height + 40 for _, r in rows)), 255); d = ImageDraw.Draw(out); y = 0
    for lab, r in rows:
        d.text((10, y + 4), lab, font=L, fill=110); out.paste(r, (10, y + 36)); y += r.height + 40
    out.save(os.path.join(ROOT, 'specimen', 'press-roman.png'), optimize=True)


def charset():
    im = Image.new('L', (3400, 2400), 255); d = ImageDraw.Draw(im)
    for j, (face, style) in enumerate(STYLES):
        F = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'otf', f'ComposerPressRoman-{style}.otf'), 150)
        for i, l in enumerate(CHARSET): d.text((20, 160 + i * 180 + j * 580), l, font=F, fill=0, anchor='ls')
    im.save(os.path.join(ROOT, 'specimen', 'press-roman-charset.png'), optimize=True)


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'specimen'), exist_ok=True)
    compare(); charset()
