import sys
from PIL import Image, ImageDraw, ImageFont
font, text, out = sys.argv[1], sys.argv[2], sys.argv[3]
size = int(sys.argv[4]) if len(sys.argv) > 4 else 120
lines = text.split('|')
f = ImageFont.truetype(font, size)
W = max(int(f.getlength(l)) for l in lines) + 40
H = int(size * 1.35) * len(lines) + 20
im = Image.new('L', (W, H), 255); d = ImageDraw.Draw(im)
for i, l in enumerate(lines):
    y = 10 + i * int(size * 1.35)
    d.text((20, y), l, font=f, fill=0)
im.save(out)
