"""Samples from crops of bold and italic text that the user cut out of other troff manuals, which have no OCR:
the Fifth Edition manual's bold (scans/v5-bold/) and italic (scans/v5-italic/), and the 4.2BSD Programmer's
Supplementary Documents' bold (scans/bsd42-bold/).  Each letter is recognised by matching it against the fonts
built so far, at its line's x-height: each letter is
recognised by matching it against the bold built so far (and the roman, so roman letters in the crops are told
apart), at its line's x-height; only clear matches are kept.
    crop_occurrences() -> {(style, glyph): [(occurrence, point size, baseline)]}  in the form average.py uses
(the Fifth Edition's bold crops hold some roman too, so they are also matched against the roman, and only clear bold
matches are kept; the others are all of their style)"""
import os, sys, glob, pickle, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, BUILD, SCANS
from segment import group, bbox
from PIL import Image, ImageDraw, ImageFont
R=600/432
NAMES=list('abcdefghijklmnopqrstuvwxyz')+['f_i','f_l','f_f']+list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')+\
      ['zero','one','two','three','four','five','six','seven','eight','nine']
CHAR={n:(n if len(n)==1 else {'f_i':'\ufb01','f_l':'\ufb02','f_f':'\ufb00'}.get(n,n)) for n in NAMES}
for i,f in enumerate(['zero','one','two','three','four','five','six','seven','eight','nine']): CHAR[f]=str(i)
def load(f):
    g=np.asarray(Image.open(f).convert('L'),np.float32)/255
    bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((25,25),np.uint8)),(0,0),12)
    return np.clip(g/np.maximum(bg,1e-3),0,1)
def lines(g):
    on=(g<0.5).sum(1)>1; out=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            if j-i>8: out.append((i,j))
            i=j
        else: i+=1
    return out
def render(font, ch, px):
    """the glyph rendered with its x-height px pixels: (ink, x of the ink's left edge, baseline row)"""
    size=max(8,int(round(px*1000/XH[font])))
    f=ImageFont.truetype(os.path.join(ROOT,'fonts','otf',f'CatTime-{font}.otf'),size)
    im=Image.new('L',(size*2,size*2),0); ImageDraw.Draw(im).text((size//2,size*1.4),ch,font=f,fill=255,anchor='ls')
    a=np.asarray(im,np.float32)/255; ys,xs=np.nonzero(a>0.5)
    return a[ys.min():ys.max()+1,xs.min():xs.max()+1], int(size*1.4)-ys.min()
XH={}
def ncc(a,b):
    a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
def compare(ink, base_off, tmpl, tbase):
    """the best normalised correlation of a letter with a template, both placed on their baselines, over small shifts"""
    Bc=max(base_off,tbase)+5; H=Bc+max(ink.shape[0]-base_off,tmpl.shape[0]-tbase)+5
    W=max(ink.shape[1],tmpl.shape[1])+12
    A=np.zeros((H,W),np.float32); A[Bc-base_off:Bc-base_off+ink.shape[0],6:6+ink.shape[1]]=ink
    A=cv2.GaussianBlur(A,(0,0),0.8)
    B=np.zeros_like(A); best=-1.0
    for dx in range(-3,4):
        for dy in range(-2,3):
            y=Bc-tbase+dy; x=6+dx+(ink.shape[1]-tmpl.shape[1])//2
            if y<0 or x<0 or y+tmpl.shape[0]>H or x+tmpl.shape[1]>W: continue
            B[:]=0; B[y:y+tmpl.shape[0],x:x+tmpl.shape[1]]=tmpl; best=max(best,ncc(A,cv2.GaussianBlur(B,(0,0),0.8)))
    return best
# (directory, tag, style, the fonts its letters are matched against)
SOURCES=[('v5-bold','v5','Bold',('Bold','Regular')),('bsd42-bold','bsd','Bold',('Bold',)),('v5-italic','v5i','Italic',('Italic',))]
STYLE_KEY={'Bold':'B','Italic':'I','Regular':'R'}
def dollars(XH_AVG):
    """the bold $ from scans/v5-bold-dollar/: each crop holds a $ and a figure ($1, $2), the figure giving the size"""
    from paths import AVG
    out=[]; k=1000*6/(36*R)
    for path in sorted(glob.glob(os.path.join(SCANS,'v5-bold-dollar','*.*'))):
        g=load(path)
        n_,lab,st,_=cv2.connectedComponentsWithStats((g<0.55).astype(np.uint8),8)
        comps=sorted([i for i in range(1,n_) if st[i][4]>=20],key=lambda i:st[i][0])
        if len(comps)<2: continue
        fig=comps[-1]; dol=[i for i in comps[:-1]]
        figname='one' if os.path.basename(path).startswith('dollar-1') else 'two'
        z=np.load(os.path.join(AVG,'B',figname+'.npz')); r=np.nonzero((z['ink'].astype(np.float32)>0.5).any(1))[0]
        fh=st[fig][3]; pts=fh*k/(r[-1]-r[0]+1)*10/10
        base=float(st[fig][1]+st[fig][3])
        x0=min(st[i][0] for i in dol); y0=min(st[i][1] for i in dol); x1=max(st[i][0]+st[i][2] for i in dol); y1=max(st[i][1]+st[i][3] for i in dol)
        P=3; X0_,Y0_=max(x0-P,0),max(y0-P,0); X1_,Y1_=min(x1+P,g.shape[1]),min(y1+P,g.shape[0])
        m=np.isin(lab[Y0_:Y1_,X0_:X1_],dol); m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
        ink=((1-g[Y0_:Y1_,X0_:X1_])*m*255).astype(np.uint8)
        out.append((dict(ink=ink,x0=X0_,y0=Y0_,X0=x0,name='dollar',conf=100,specimen=('v5',os.path.basename(path))),pts*1.0,base))
    return out
def crop_occurrences(verbose=False):
    cache=os.path.join(BUILD,'crops.pkl')
    if os.path.exists(cache): return pickle.load(open(cache,'rb'))
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    for fn in ('Bold','Regular','Italic'):
        f=TTFont(os.path.join(ROOT,'fonts','otf',f'CatTime-{fn}.otf')); gs=f.getGlyphSet()
        XH[fn]=float(np.median([(lambda p:(gs[c].draw(p),p.bounds[3]-p.bounds[1])[1])(BoundsPen(gs)) for c in 'xvwz']))
    # the scale of the averages (before they are thinned): the x-height of the bold's averaged x v w z
    from paths import AVG
    def h(st,c):
        z=np.load(os.path.join(AVG,st,c+'.npz')); r=np.nonzero((z['ink'].astype(np.float32)>0.5).any(1))[0]; return r[-1]-r[0]+1
    XH_AVG={fn:float(np.median([h(STYLE_KEY[fn],c) for c in 'xvwz'])) for fn in ('Bold','Italic')}
    out={}; tm={}; stats=[0,0]
    for path,src,style,fonts in [(p,src,style,fonts) for d,src,style,fonts in SOURCES
                                 for p in sorted(glob.glob(os.path.join(SCANS,d,'*.jpg')))]:
        slant=0.2 if style=='Italic' else 0.0
        g=load(path)
        n_,lab,st,_=cv2.connectedComponentsWithStats((g<0.55).astype(np.uint8),8)
        for (y0,y1) in lines(g):
            comps=[dict(id=i,x=st[i][0],y=st[i][1],w=st[i][2],h=st[i][3]) for i in range(1,n_)
                   if st[i][4]>=4 and y0<=st[i][1]+st[i][3]/2<y1]
            if len(comps)<3: continue
            gs=[G for G in group(comps,slant,y1,frac=0.3)]
            bx=[bbox(G) for G in gs]; hs=np.array([b[3]-b[1] for b in bx]); bots=np.array([b[3] for b in bx])
            # the x-height: the shortest cluster of letter heights (dots and commas aside); short crops of a word or
            # two have too few letters for a median of the shorter half
            lo=hs[hs>=0.6*np.median(hs)].min()
            small=(hs>=lo)&(hs<=1.15*lo)
            if small.sum()<1: continue
            xh=float(np.median(hs[small])); base=float(np.median(bots[small]))
            # a line set all in capitals (or figures) has no x-height to size it by, and its C O S V W X Z would
            # pass for lower case: only lines with letters at least a quarter taller than the x-height
            if hs.max()<1.25*xh: continue
            if xh<12: continue
            key=int(round(xh))
            if key not in tm:
                tm[key]={(fn,n):render(fn,CHAR[n],xh) for fn in ('Bold','Regular','Italic') for n in NAMES}
            for G,b in zip(gs,bx):
                x0,yy0,x1,yy1=b
                if yy1-yy0<0.5*xh: continue
                m=np.isin(lab[yy0:yy1,x0:x1],[c['id'] for c in G])
                ink=(1-g[yy0:yy1,x0:x1])*m
                scores=sorted(((compare(ink,int(round(base-yy0)),t,tb),fn,n) for (fn,n),(t,tb) in tm[key].items() if fn in fonts),reverse=True)
                s0,fn,n=scores[0]
                second=next(s for s in scores[1:] if s[2]!=n)[0]
                stats[1]+=1
                # 1 l I i are much alike in the bold: they need a clearer margin
                need=0.1 if n in ('one','l','I','i') else 0.04
                if fn!=style or s0<(0.8 if src=='v5' else 0.7) or s0-second<need: continue
                # a group much wider or narrower than the letter it matches is two letters, or a piece of one
                tw=tm[key][(fn,n)][0].shape[1]
                if not 0.8<=(x1-x0)/tw<=1.25: continue
                stats[0]+=1
                P=3; X0_=max(x0-P,0); Y0_=max(yy0-P,0)
                Y1_=min(yy1+P,g.shape[0]); X1_=min(x1+P,g.shape[1])
                m2=np.zeros((Y1_-Y0_,X1_-X0_),bool); m2[yy0-Y0_:yy1-Y0_,x0-X0_:x1-X0_]=m
                ink2=((1-g[Y0_:Y1_,X0_:X1_])*m2*255).astype(np.uint8)
                # its size: as many points as make its x-height the bold's, at troff's 600 dpi scale
                k=1000*6/(36*R)            # font units per px per point
                pts=xh*k/XH_AVG[style]
                occ=dict(ink=ink2,x0=X0_,y0=Y0_,X0=x0,name=n,conf=100,specimen=(src,os.path.basename(path)))
                out.setdefault((STYLE_KEY[style],n),[]).append((occ,pts,base))
    out[('B','dollar')]=dollars(XH_AVG)
    if verbose: print(f'{stats[0]} of {stats[1]} letters recognised as bold; {len(out[("B","dollar")])} bold $')
    pickle.dump(out,open(cache,'wb'))
    return out
if __name__=='__main__':
    o=crop_occurrences(True)
    for st in 'BI': print(st,' '.join(f'{n}:{len(v)}' for (s,n),v in sorted(o.items()) if s==st))
