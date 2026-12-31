"""Specimen images in specimen/.

    python3 tools/specimen.py

specimen-lines.png: every face in a line of text, its alphabets and signs.  ascii.png: every face's printable
ASCII (0x21-0x7E) in code order, a character the face lacks as an empty box.  compare-<face>.png: the
specimen's alphabet lines as scanned, each with the font set beneath it in the same cells.
"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build import VERSIONS, NAMES, ITALIC, AVS_UNIT
from sources import AVS
ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'specimen')
LABEL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def fontpath(face):
    return os.path.join(ROOT, 'fonts', 'otf', f'Olivetti{face}-{"Italic" if face in ITALIC else "Regular"}.otf')

TEXT = 'The quick brown fox jumps over the lazy dog. 1234567890'
SIGNS = '!@#$%¢&*()-_=+½¼?/"\':;,.'
info = json.load(open(os.path.join(ROOT, 'build', 'fonts.json')))
FACES = [f for f in VERSIONS if f in info]       # (the faces built)

def size(face, base):
    """the same size on paper: a p-pitch face is set 10/p the size of a 10-pitch one (a proportional face as a
    10-pitch one: set at 12 pt, it prints at the typewriter's size)"""
    return int(round(base * 10 / pitch(face)))

def pitch(face):
    return 10 if info[face]['pitch'] == 'PS' else info[face]['pitch']

def kind(face):
    return 'proportional' if info[face]['pitch'] == 'PS' else f'{info[face]["pitch"]} pitch'

def lines():
    W, base = 2400, 60
    lab = ImageFont.truetype(LABEL, 24)
    rows = []
    for face in FACES:
        f = ImageFont.truetype(fontpath(face), size(face, base))
        rows.append(('label', f'Olivetti {NAMES[face]}  ({kind(face)})', lab))
        rows.append(('text', TEXT, f))
        rows.append(('text', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz', f))
        rows.append(('text', SIGNS, f))
    H = sum(38 if r[0] == 'label' else int(base * 1.25) for r in rows) + 40
    im = Image.new('L', (W, H), 255); d = ImageDraw.Draw(im); y = 20
    for r in rows:
        if r[0] == 'label': y += 10; d.text((40, y), r[1], font=r[2], fill=110); y += 28
        else: d.text((40, y), r[1], font=r[2], fill=0); y += int(base * 1.25)
    im.save(os.path.join(OUT, 'specimen-lines.png'))

def ascii_chart():
    chars = [chr(c) for c in range(0x21, 0x7F)]
    rows = [chars[:31], chars[31:63], chars[63:]]
    cw, ch, base = 72, 96, 64
    lab = ImageFont.truetype(LABEL, 24); small = ImageFont.truetype(LABEL, 13)
    W = 40 + 32 * cw + 20; block = 40 + 3 * ch + 24
    im = Image.new('L', (W, 30 + block * len(FACES)), 255); d = ImageDraw.Draw(im); y = 30
    for face in FACES:
        f = ImageFont.truetype(fontpath(face), size(face, base))
        cmap = TTFont(fontpath(face)).getBestCmap()
        have = sum(ord(c) in cmap for c in chars)
        d.text((40, y), f'Olivetti {NAMES[face]}  ({have} of {len(chars)})', font=lab, fill=90); y += 40
        for r, row in enumerate(rows):
            for i, c in enumerate(row):
                x = 40 + (i + (1 if r == 0 else 0)) * cw; top = y + r * ch
                d.text((x + 3, top), f'{ord(c):02X}', font=small, fill=150)
                if ord(c) in cmap: d.text((x + cw / 2, top + ch - 22), c, font=f, fill=0, anchor='ms')
                else: d.rectangle((x + 14, top + 22, x + cw - 14, top + ch - 14), outline=170, width=2)
        y += 3 * ch + 24
    im.save(os.path.join(OUT, 'ascii.png'))

def compare(face):
    """compare-<face>.png: each alphabet line of the specimen as scanned, and the font beneath it, each character
    in the cell of the one it was made from, the cells' edges marked: what looks odd in both is in the original"""
    import pickle, numpy as np
    from read import block_gray
    data = pickle.load(open(os.path.join(ROOT, 'build', f'occ-{face}.pkl'), 'rb'))
    p = float(np.median([q for q, _ in data['pitches']]))
    S = 0.5                                                   # output pixels per scan pixel
    if face in AVS:      # p is the unit: a character's slug is its units wide, AVS_UNIT font units each
        units = json.load(open(os.path.join(ROOT, 'build', f'units-{face}.json')))['units']
        f = ImageFont.truetype(fontpath(face), int(round(p * S * 1000 / AVS_UNIT)))
        u = p; half = lambda o: u * units[o['ch']] / 2
        p = 4 * p                                             # (the line's height, as for a 10-pitch cell)
    else:
        f = ImageFont.truetype(fontpath(face), int(round(p * S / 0.6)))   # an advance (600 units) a cell wide
        half = lambda o: p / 2
    lab = ImageFont.truetype(LABEL, 20)
    by = {}
    for o in data['occ']:
        if o.get('ref'): by.setdefault((o['scan'], o['line']), []).append(o)
    panels = []
    for (scan, line), occ in sorted(by.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        occ.sort(key=lambda o: o['x0'])
        x0b, x1b, y0b, y1b = line[1]
        g = block_gray(scan, line[1], occ[0].get('factor', 1.0))
        X0 = int(occ[0]['x0'] - half(occ[0])) - 4; X1 = int(occ[-1]['x0'] + half(occ[-1])) + 4
        base = float(np.median([o['base'] for o in occ]))
        Y0 = int(base - 1.15 * p * 1.25); Y1 = int(base + 0.7 * p * 1.25)
        crop = g[max(0, Y0):Y1, max(0, X0):X1]
        top = Image.fromarray((np.clip(crop / max(np.median(crop), 0.3), 0, 1) * 255).astype(np.uint8))
        top = top.resize((max(1, int(top.width * S)), max(1, int(top.height * S))), Image.LANCZOS)
        bot = Image.new('L', top.size, 255); d = ImageDraw.Draw(bot)
        for o in occ:
            d.text(((o['x0'] - half(o) - X0) * S, (o['base'] - Y0) * S), o['ch'], font=f, fill=0, anchor='ls')
        for im in (top, bot):
            d2 = ImageDraw.Draw(im)
            for o in occ: d2.line([((o['x0'] - half(o) - X0) * S, 0), ((o['x0'] - half(o) - X0) * S, 6)], fill=150)
        panels.append((f'scan: {scan}', top)); panels.append(('font', bot))
    W = max(im.width for _, im in panels) + 20; H = sum(im.height + 30 for _, im in panels) + 40
    out = Image.new('L', (W, H), 255); d = ImageDraw.Draw(out); y = 10
    d.text((10, y), f'Olivetti {NAMES[face]}: the specimen\'s alphabet lines, and the font', font=lab, fill=60); y += 30
    for name, im in panels:
        d.text((10, y), name, font=lab, fill=120); out.paste(im, (10, y + 24)); y += im.height + 30
    out.save(os.path.join(OUT, f'compare-{face}.png'))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    lines(); ascii_chart()
    for face in [a for a in sys.argv[1:] if a in FACES] or FACES:
        compare(face)
