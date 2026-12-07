"""Specimen images in specimen/: the fonts set in lines, and each style beside its scans.

    python3 tools/specimen.py

compare-<Style>.png: the card's type list above the same characters set in the font, at the same cap height.
display-<Style>.png: each display line (12-48 p) of the card's other side above the same text set in the font,
at the size that makes the line as long (the word spaces of the card are justified; the font's are not).
"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'common'))
from sheets import SHEETS, DISPLAY, STYLES
from segment import load, components, group, bbox
ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'specimen')
LABEL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
CARDS = {'Regular': 'Jowa 73 (Times normal)', 'Italic': 'Jowa 75 (Times kursiv)', 'Bold': 'Jowa 74 (Times halbfett)'}

def fontpath(st): return os.path.join(ROOT, 'fonts', 'otf', f'MetalTime-{st}.otf')

TEXT = ['Die Zeitung war das erste Druckwerk, das täglich in die Hand jedes Lesers',
        'kam. Für ihren engen Satz in schmalen Spalten zeichnete man eine Schrift,']
SETS = {
    'Regular': ['abcdefghijklmnopqrstuvwxyz äöü ß fi fl ff ffi ffl', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ÄÖÜ',
                '1234567890 & .·,:;-–—!?’‘„“”»«()[]§*†', 'àâçéèêëîïôûù æœ ÆŒ ÉÈÊËÇ'],
    'Italic': ['abcdefghijklmnopqrstuvwxyz äöü ß fi fl ff ffi ffl', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ÄÖÜ',
               '1234567890 & .·,:;-–—!?’‘„“”»«()[]§*†', 'àâçéèêëîïôûù æœ ÆŒ ÉÈÊËÇ'],
    'Bold': ['abcdefghijklmnopqrstuvwxyz äöü ß fi fl ff ffi ffl', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ÄÖÜ',
             '1234567890 & .·,:;-–—!?’‘„“”»«()[]§*†', 'àâçéèêëîïôûù æœ ÆŒ ÉÈÊËÇ'],
}
ALTS = {'Regular': 'f g j fi fl ff ffi ffl', 'Italic': 'f j fi fl ff ffi ffl'}

def lines():
    W, size = 2400, 64
    lab = ImageFont.truetype(LABEL, 26)
    rows = []
    for st in STYLES:
        f = ImageFont.truetype(fontpath(st), size)
        rows.append(('label', f'Metal Time {st}', lab))
        for t in SETS[st]: rows.append(('text', t, f, ['liga']))
        if st in ALTS:
            rows.append(('text', f'{ALTS[st]}   (ss01: Bauer’s)', f, ['liga', 'ss01']))
        for t in TEXT: rows.append(('text', t, f, ['liga']))
    H = sum(44 if r[0] == 'label' else int(size * 1.3) for r in rows) + 60
    im = Image.new('L', (W, H), 255); d = ImageDraw.Draw(im); y = 30
    for r in rows:
        if r[0] == 'label':
            y += 14; d.text((40, y), r[1], font=r[2], fill=110); y += 30
        else:
            d.text((40, y), r[1], font=r[2], fill=0, features=r[3]); y += int(size * 1.3)
    im.save(os.path.join(OUT, 'specimen-lines.png'), optimize=True)

def compare(st):
    """the card's type list above the same characters in the font, at the same size"""
    from extract import analyse, CAP
    S = SHEETS[st]; g = load(os.path.join(ROOT, 'scans', S['scan']))
    x0, y0, x1, y1 = S['boxes'][0][0], S['boxes'][0][1], 9600, S['boxes'][1][3]
    crop = Image.fromarray((g[y0:y1, x0:x1] * 255).astype(np.uint8))
    _, boxes = analyse(st)
    G = S['glyphs']
    cap_px = np.median([boxes[1]['bboxes'][int(G[c][0].split('.')[1])][3] - boxes[1]['bboxes'][int(G[c][0].split('.')[1])][1]
                        for c in 'HEIL'])
    f = ImageFont.truetype(fontpath(st), int(round(cap_px / CAP * 1000)))
    ren = Image.new('L', crop.size, 255); d = ImageDraw.Draw(ren)
    for t, bi in (('abcdefghijklmnopqrstuvwxyz', 0), ('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 1)):
        a, b = boxes[bi]['base']; first = boxes[bi]['bboxes'][0][0]
        d.text((first - x0, a + b * first - y0), t, font=f, fill=0, anchor='ls')
    w = 2400; s = w / crop.width; h = int(crop.height * s)
    lab = ImageFont.truetype(LABEL, 30); L = 56
    both = Image.new('L', (w, 2 * (L + h) + 24), 255); d = ImageDraw.Draw(both)
    d.text((10, 12), f'SCAN  ·  Johannes Wagner specimen card {CARDS[st]}, type list (Drucktypenverzeichnis)',
           font=lab, fill=90)
    both.paste(crop.resize((w, h), Image.LANCZOS), (0, L))
    y = L + h + 12
    d.line((0, y, w, y), fill=170, width=2)
    d.text((10, y + 12), f'RENDERED  ·  the alphabets set in Metal Time {st}, at the same cap height and baseline'
           ' (the card letterspaces its capitals; the font does not)', font=lab, fill=90)
    both.paste(ren.resize((w, h), Image.LANCZOS), (0, y + L))
    both.save(os.path.join(OUT, f'compare-{st}.png'), optimize=True)

def display(st):
    """each display line of the card above the same text in the font, as long"""
    scan, lines_ = DISPLAY[st]; g = load(os.path.join(ROOT, 'scans', scan))
    probe = ImageDraw.Draw(Image.new('L', (1, 1)))
    out = []
    for (y0, y1), text in lines_:
        comps, _, _ = components(g, (3650, y0, 7900, y1), minarea=100)
        gs = [bbox(G) for G in group(comps)]
        x0 = min(q[0] for q in gs); x1 = max(q[2] for q in gs); base = np.median([q[3] for q in gs])
        crop = Image.fromarray((g[y0:y1, x0 - 20:x1 + 20] * 255).astype(np.uint8))
        f = ImageFont.truetype(fontpath(st), 200)
        l, _, r, _ = probe.textbbox((0, 0), text, font=f, anchor='ls')
        f = ImageFont.truetype(fontpath(st), int(round(200 * (x1 - x0) / (r - l))))
        ren = Image.new('L', crop.size, 255); d = ImageDraw.Draw(ren)
        l, _, _, _ = d.textbbox((0, 0), text, font=f, anchor='ls')
        d.text((20 - l, base - y0), text, font=f, fill=0, anchor='ls')
        out += [crop, ren]
    W = max(o.width for o in out)
    im = Image.new('L', (W, sum(o.height for o in out) + 10 * len(out)), 255); y = 0
    for k, o in enumerate(out):
        im.paste(o, (0, y)); y += o.height + (30 if k % 2 else -10) + 10
    im.thumbnail((1600, 10000), Image.LANCZOS)
    im.save(os.path.join(OUT, f'display-{st}.png'), optimize=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    lines()
    for st in STYLES: compare(st); display(st)
