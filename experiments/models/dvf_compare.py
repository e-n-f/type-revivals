"""Compare lower cases: references, the rule-based prototypes, and DeepVecFont-v2's two outputs.

    python3 dvf_compare.py <out.png> <label>=<source> ...

Each source is one of:
    font:<path.ttf>            a-z drawn from a font, at the model's scale (64 px to 1000 units)
    raster:<merge_64.png>      the model's image-decoder output for a-z (the lower glyph of each tile)
    vector:<row.png>           a row made by dvf_row.py
    image:<path>               any picture, scaled to the row height (a scan, a specimen crop)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageOps
from dvf_prepare import render

CELL, H = 64, 64
CHARS = 'abcdefghijklmnopqrstuvwxyz'

def strip(src):
    kind, path = src.split(':', 1)
    if kind == 'font':
        from fontTools.ttLib import TTFont
        f = TTFont(path); cmap = f.getBestCmap()
        im = Image.new('L', (CELL * 26, H), 255)
        for i, c in enumerate(CHARS):
            w = f['hmtx'][cmap[ord(c)]][0]
            im.paste(Image.fromarray(render(path, c, w)), (CELL * i, 0))
        return im
    if kind == 'raster':
        g = Image.open(path).convert('L')
        im = Image.new('L', (CELL * 26, H), 255)
        for i in range(26):
            k = 26 + i
            x, y = 2 + (k % 8) * 66, 2 + (k // 8) * 130
            im.paste(ImageOps.invert(g.crop((x, y + 64, x + 64, y + 128))), (CELL * i, 0))
        return im
    im = Image.open(path).convert('L')
    return im.resize((round(im.width * H / im.height), H))

def main():
    out, items = sys.argv[1], [a.split('=', 1) for a in sys.argv[2:]]
    strips = [(label, strip(src)) for label, src in items]
    lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    W = max(s.width for _, s in strips) + 20
    img = Image.new('L', (W, sum(H + 30 for _ in strips) + 10), 255)
    d = ImageDraw.Draw(img); y = 5
    for label, s in strips:
        d.text((10, y), label, font=lab, fill=90); y += 22
        img.paste(s, (10, y)); y += H + 8
    img.save(out)
    print('wrote', out)

if __name__ == '__main__':
    main()
