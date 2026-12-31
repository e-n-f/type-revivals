"""Specimen images in specimen/.

    python3 tools/specimen.py [face ...]

compare-<Face>.png: each line of the page at the size the font is drawn from, as scanned, with the font set
beneath it at the same scale from the same left edge (only the word spaces may differ).  text-<Face>.png: the
font in a paragraph, at three sizes.
"""
import os, sys, pickle, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import read as R, sources as S
from build import VERSIONS, SIZE, SOURCES, psname_of, full_name, SWASH, sizes_text
ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'specimen')
LABEL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
TEXT = ("Stephenson Blake's Caslon Letter Foundry, Sheffield, cast this face as founders' type in sizes from "
        "6 to 72 point. The quick brown fox jumps over the lazy dog; afflicted, officious, efficacious. "
        "£1,234,567.89 - & ‘Old Face’ figures?")


def fontpath(face):
    return os.path.join(ROOT, 'fonts', 'otf', psname_of(face) + '.otf')


def compare(face):
    d = pickle.load(open(os.path.join(R.BUILD, f'read-{face}.pkl'), 'rb'))
    g = R.gray(d['scan']); srcs = SOURCES.get(face, [SIZE[face]])
    sc = pickle.load(open(os.path.join(R.BUILD, f'glyphs-{face}.pkl'), 'rb'))[3].get('scales', {SIZE[face]: (1, 1)})
    lab = ImageFont.truetype(LABEL, 40)
    rows = []
    for li, L in enumerate(d['lines']):
        size = L['size']
        if size not in srcs or L['text'] is None: continue
        # the font at the print's scale: its em is the size's em over the size's vertical scale
        E = R.em_px(size)
        F = ImageFont.truetype(fontpath(face), int(round(E / sc[size][1])), layout_engine=ImageFont.Layout.RAQM)
        occ = [o for o in d['occ'] if o['line'] == li]
        x0 = min(o['x0'] for o in occ); x1 = max(o['x1'] for o in occ)
        base = float(np.median([o['base'] for o in occ]))
        top, bot = int(base - 0.85 * E), int(base + 0.32 * E)
        # (an italic's reading is upright: its line found on the page as scanned, where it leans right)
        sh = d.get('shear')
        lean = int(sh[0] * 0.85 * E) if sh else 0
        xs = int(round(R.unsheared_x(x0, base, sh)))
        w = x1 - x0 + 80 + lean
        scan = Image.fromarray((np.clip(g[top:bot, xs - 40:xs - 40 + w], 0, 1) * 255).astype(np.uint8))
        font = Image.new('L', scan.size, 255); dr = ImageDraw.Draw(font)
        # the font's line starts where the scan's first ink does, at the baseline; a sort with no character of its own
        # by the letters it is reached from and its feature: a swash by swsh, a uniform figure by lnum, c-t and Q-U
        # by dlig, the long s's ligatures by liga
        x, text = 40, L['text']
        spell = {S.CT: 'ct', S.QU: 'QU', S.Qu: 'Qu', S.FF_OLD: 'ff', **{v: k for k, v in S.LONG.items() if v != 'ﬅ'}}
        lined = {v: d for d, v in S.LINING.items()}
        dligs = {S.CT, S.QU, S.Qu}
        tag = lambda c: 'swsh' if c in SWASH else 'lnum' if c in lined else 'dlig' if c in dligs else ''
        spelt = lambda c: spell.get(SWASH.get(c, c), SWASH.get(c)) or lined.get(c) or spell.get(c, c)
        runs = [(k, ''.join(spelt(c) for c in grp)) for k, grp in __import__('itertools').groupby(text, tag)]
        for ft, run in runs:
            f = ['liga'] + ([ft] if ft else [])     # (dlig only for its own sorts: Cheltenham's alphabet sets s t)
            dr.text((x, base - top), run, font=F, fill=0, anchor='ls', features=f)
            x += dr.textlength(run, font=F, features=f)
        cap = Image.new('L', (scan.width, 56), 255)
        ImageDraw.Draw(cap).text((0, 8), f'scan, {size} point', font=lab, fill=90)
        rows += [cap, scan, font]
    W = max(r.width for r in rows); H = sum(r.height for r in rows) + 80
    out = Image.new('L', (W, H), 255); dr = ImageDraw.Draw(out)
    what = f'the lines of its {sizes_text(face)}' if face in SOURCES else f'the page\'s {SIZE[face]} point lines'
    dr.text((0, 10), f'{full_name(face)}: {what}, and the font beneath each', font=lab, fill=0)
    y = 80
    for r in rows: out.paste(r, (0, y)); y += r.height
    out.resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(OUT, f'compare-{face}.png'))


def text(face):
    lab = ImageFont.truetype(LABEL, 22)
    out = Image.new('L', (1800, 2400), 255); dr = ImageDraw.Draw(out); y = 20
    for px in (72, 44, 28):
        F = ImageFont.truetype(fontpath(face), px, layout_engine=ImageFont.Layout.RAQM)
        dr.text((20, y), f'{px} px', font=lab, fill=120); y += 34
        words, line = TEXT.split(), ''
        for w in words:
            t = (line + ' ' + w).strip()
            if dr.textlength(t, font=F, features=['liga']) > 1740:
                dr.text((20, y + px), line, font=F, fill=0, anchor='ls', features=['liga']); y += int(px * 1.25); line = w
            else: line = t
        dr.text((20, y + px), line, font=F, fill=0, anchor='ls', features=['liga']); y += int(px * 1.25) + 30
    out.crop((0, 0, 1800, y)).save(os.path.join(OUT, f'text-{face}.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for face in [a for a in sys.argv[1:] if a in VERSIONS] or VERSIONS:
        compare(face); text(face)
