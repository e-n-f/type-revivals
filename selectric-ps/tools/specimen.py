"""Sheets for checking the fonts against their sources.

    python3 tools/specimen.py [Arcadia ...]   ->  specimen/compare-<Face>.png, specimen/specimen.png

compare-<Face>.png: each of the face's lines on the Electronic 50's page (or, for Essay, the catalogue's), and
under it the same text set in the font at the page's scale, from the same left edge: a width that is wrong
shows as the line running long or short.
"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import sources as S
import read as R
import build as B

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'specimen')
SHRINK = 3


def fontfile(face):
    style = 'Italic' if face in B.ITALIC else 'Regular'
    return os.path.join(ROOT, 'fonts', 'otf', f'SelectricPS{face}-{style}.otf')


def compare(face, ppu):
    rows = []
    lines = [l for l in S.lines(face) if l[0] == S.WHEEL] or S.lines(face)
    for scan, box, text in lines:
        if scan != S.WHEEL: ppu_l = 20.2
        else: ppu_l = ppu
        ink = R.ink_of(scan, box)
        cols = np.nonzero((ink > 0.5).any(0))[0]
        x0 = int(cols[0]) if len(cols) else 0
        g = (255 - ink * 255).astype(np.uint8)
        f = ImageFont.truetype(fontfile(face), int(round(ppu_l * 10)))     # 1000 units to the em, 100 to the unit
        im = Image.new('L', (g.shape[1], g.shape[0] + 40), 255)
        d = ImageDraw.Draw(im)
        l, t, r, b = d.textbbox((0, 0), text, font=f, anchor='ls')
        base = g.shape[0] - 70
        d.text((x0 - l, base), text, font=f, fill=0, anchor='ls')
        rows += [Image.fromarray(g), im]
    W = max(r.width for r in rows); H = sum(r.height for r in rows)
    out = Image.new('L', (W, H), 255); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height
    out = out.resize((W // SHRINK, H // SHRINK), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, f'compare-{face}.png'), optimize=True)


TEXT = ['The IBM Electronic Typewriter 50 offers the distinctive appearance',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 1234567890']


def specimen(faces):
    size = 48; rows = []
    for face in faces:
        f = ImageFont.truetype(fontfile(face), size); lab = ImageFont.truetype(fontfile(face), 30)
        h = int(size * 1.25)
        im = Image.new('L', (1900, 40 + h * len(TEXT) + 20), 255); d = ImageDraw.Draw(im)
        d.text((20, 8), 'Selectric PS ' + B.NAMES[face], font=lab, fill=90)
        for i, t in enumerate(TEXT): d.text((20, 40 + h * (i + 1) - 12), t, font=f, fill=0, anchor='ls')
        rows.append(im)
    out = Image.new('L', (1900, sum(r.height for r in rows)), 255); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height
    out.save(os.path.join(OUT, 'specimen.png'), optimize=True)


if __name__ == '__main__':
    faces = [a for a in sys.argv[1:] if a in S.FACES] or S.FACES
    ppu = json.load(open(os.path.join(ROOT, 'build', 'widths.json'))).get('ppu', R.UNIT / 0.993)
    for face in faces:
        if os.path.exists(fontfile(face)): compare(face, ppu)
    specimen([f for f in S.FACES if os.path.exists(fontfile(f))])
