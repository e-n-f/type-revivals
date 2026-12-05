"""Lay out DeepVecFont-v2's best a-z from a results page as one image row.

    python3 dvf_row.py <results/0000/svgs_merge/*.html> <out.png> [cell px]

The test script writes the best of its samples for each of the 52 letters (by agreement with its own
raster output), then the inputs. a-z are the 27th to 52nd. Each is drawn in the 24-unit box the model
works in, so all letters share one scale and baseline.
"""
import io, re, sys
import cairosvg
from PIL import Image

html, out = sys.argv[1], sys.argv[2]
cell = int(sys.argv[3]) if len(sys.argv) > 3 else 120
svgs = re.findall(r'<svg.*?</svg>', open(html).read(), re.S)[:52]
row = Image.new('L', (cell * 26, cell), 255)
for i, s in enumerate(svgs[26:52]):
    s = re.sub(r'width="[^"]*" height="[^"]*"', f'width="{cell}px" height="{cell}px"', s, count=1)
    png = cairosvg.svg2png(bytestring=s.encode(), background_color='white')
    row.paste(Image.open(io.BytesIO(png)).convert('L').resize((cell, cell)), (cell * i, 0))
row.save(out)
print('wrote', out)
