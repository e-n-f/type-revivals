"""The screenshot of page 4 above the same lines set in Wide Time, at the screenshot's scale.

    python3 tools/specimen.py  ->  specimen/compare.png"""
import os, sys, pickle
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from text import PAGES
from extract import BUILD, SCANS, ROOT

upp = pickle.load(open(os.path.join(BUILD, 'scale.pkl'), 'rb'))['upp']
scan = Image.open(os.path.join(SCANS, 'tally-4.png')).convert('L').crop((60, 0, 2278, 1250))
F = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'otf', 'WideTime-Regular.otf'), round(1000 / upp))
im = Image.new('L', scan.size, 255); d = ImageDraw.Draw(im)
for i, l in enumerate(PAGES[4].replace('_', '').split('\n')[:12]):
    d.text((10, 15 + i * 103), l, font=F, fill=0)
both = Image.new('L', (scan.width, scan.height * 2 + 20), 255)
both.paste(scan, (0, 0)); both.paste(im, (0, scan.height + 20))
both = both.resize((both.width // 2, both.height // 2), Image.LANCZOS)
os.makedirs(os.path.join(ROOT, 'specimen'), exist_ok=True)
both.save(os.path.join(ROOT, 'specimen', 'compare.png'), optimize=True)
