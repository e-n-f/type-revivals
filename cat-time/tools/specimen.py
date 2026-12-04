"""Specimen images in specimen/.

    python3 tools/specimen.py

specimen-lines.png: the three fonts set in lines.
compare-munix.png: the troff tutorial's own font lines (MUNIX manual vol. 2A, p. 267, scans/munix-2a-0267-fonts.png),
each above the same text set in the fonts at the size troff set it there (9.2 p on the photo-reduced page, at
600 dpi), from the same starting point.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, SCANS
OUT=os.path.join(ROOT,'specimen'); os.makedirs(OUT,exist_ok=True)
LABEL='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F={'R':'Regular','I':'Italic','B':'Bold'}
def fontpath(st): return os.path.join(ROOT,'fonts','otf',f'CatTime-{F[st]}.otf')
TEXT=['The shell is a command programming language that provides an interface to the',
      'UNIX operating system. Its features include control-flow primitives, parameter',
      'passing, variables and string substitution.  Constructs such as while, if then else,']
SETS=['abcdefghijklmnopqrstuvwxyz  fi fl ff ffi ffl','ABCDEFGHIJKLMNOPQRSTUVWXYZ  0123456789',
      '! $ % & ( ) ‘ ’ * + - . , / : ; = ? [ ] |  • □ — _ ¼ ½ ¾ ° † ′ ¢ ® ©',
      '" # < > @ \\ ^ { } ~ § ‡  αβγδεζηθικλμνξοπρστυφχψω ΓΔΘΛΞΠΣΥΦΨΩ ≤≥≠≡±×÷→←↑↓∞∫√∂∇∈⊂⊃∪∩']
def lines():
    W,size=2400,60; lab=ImageFont.truetype(LABEL,26); rows=[]
    for st in 'RIB':
        f=ImageFont.truetype(fontpath(st),size); rows.append(('label',f'Cat Time {F[st]}',lab))
        for t in SETS+TEXT[:2]: rows.append(('text',t,f))
    H=sum(44 if r[0]=='label' else int(size*1.3) for r in rows)+60
    im=Image.new('L',(W,H),255); d=ImageDraw.Draw(im); y=30
    for r in rows:
        if r[0]=='label': y+=14; d.text((40,y),r[1],font=r[2],fill=110); y+=30
        else: d.text((40,y),r[1],font=r[2],fill=0,features=['liga']); y+=int(size*1.3)
    im.save(os.path.join(OUT,'specimen-lines.png'),optimize=True)
# (style, baseline in the crop, left edge of the line's first letter in the crop, text)
COMPARE=[('R',113,295,'troff and the typesetter allow four different'),('R',304,89,'(Times roman, italic and bold) and one collec-'),
         ('R',632,157,'abcdefghijklmnopqrstuvwxyz 0123456789'),('R',726,161,'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
         ('I',819,163,'abcdefghijklmnopqrstuvwxyz 0123456789'),('I',915,162,'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
         ('B',1010,163,'abcdefghijklmnopqrstuvwxyz 0123456789'),('B',1106,160,'ABCDEFGHIJKLMNOPQRSTUVWXYZ')]
def compare():
    from build import SCALE
    # the fonts are scaled to standard Times' cap height: troff's 9.2 p is the fonts' 9.2 p over the scale
    g=Image.open(os.path.join(SCANS,'munix-2a-0267-fonts.png')); em=9.2/72*600/SCALE
    lab=ImageFont.truetype(LABEL,22); strips=[]
    for st,b,x0,t in COMPARE:
        crop=g.crop((x0-30,b-75,min(x0+1750,g.width),b+30))
        f=ImageFont.truetype(fontpath(st),int(round(em)))
        ren=Image.new('L',crop.size,255); d=ImageDraw.Draw(ren)
        lb=d.textbbox((0,0),t,font=f,anchor='ls')[0]
        d.text((30-lb,75),t,font=f,fill=0,anchor='ls',features=['liga'])
        strips+=[crop,ren]
    W=max(s.width for s in strips); H=sum(s.height for s in strips)+16*len(strips)//2+50
    im=Image.new('L',(W,H),255); d=ImageDraw.Draw(im)
    d.text((10,10),'each pair: the MUNIX manual (vol. 2A, p. 267), then Cat Time at the same size and starting point',font=lab,fill=90)
    y=50
    for k,s in enumerate(strips): im.paste(s,(0,y)); y+=s.height+(16 if k%2 else 0)
    im.save(os.path.join(OUT,'compare-munix.png'),optimize=True)
if __name__=='__main__':
    lines(); compare()
