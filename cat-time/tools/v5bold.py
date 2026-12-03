"""Bold samples from crops of the Fifth Edition manual (scans/v5-bold/*.jpg), which has no OCR: each letter is
recognised by matching it against the bold built so far (and the roman, so roman letters in the crops are told
apart), at its line's x-height; only clear matches are kept.
    v5_occurrences() -> {('B', glyph): [(occurrence, point size, baseline)]}  in the form average.py uses"""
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
    B=np.zeros_like(A); best=-1.0
    for dx in range(-3,4):
        for dy in range(-2,3):
            y=Bc-tbase+dy; x=6+dx+(ink.shape[1]-tmpl.shape[1])//2
            if y<0 or x<0 or y+tmpl.shape[0]>H or x+tmpl.shape[1]>W: continue
            B[:]=0; B[y:y+tmpl.shape[0],x:x+tmpl.shape[1]]=tmpl; best=max(best,ncc(A,B))
    return best
def v5_occurrences(verbose=False):
    cache=os.path.join(BUILD,'v5bold.pkl')
    if os.path.exists(cache): return pickle.load(open(cache,'rb'))
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    for fn in ('Bold','Regular'):
        f=TTFont(os.path.join(ROOT,'fonts','otf',f'CatTime-{fn}.otf')); gs=f.getGlyphSet()
        XH[fn]=float(np.median([(lambda p:(gs[c].draw(p),p.bounds[3]-p.bounds[1])[1])(BoundsPen(gs)) for c in 'xvwz']))
    # the scale of the averages (before they are thinned): the x-height of the bold's averaged x v w z
    from paths import AVG
    def h(c):
        z=np.load(os.path.join(AVG,'B',c+'.npz')); r=np.nonzero((z['ink'].astype(np.float32)>0.5).any(1))[0]; return r[-1]-r[0]+1
    XH_AVG=float(np.median([h(c) for c in 'xvwz']))
    out={}; tm={}; stats=[0,0]
    for path in sorted(glob.glob(os.path.join(SCANS,'v5-bold','*.jpg'))):
        g=load(path)
        n_,lab,st,_=cv2.connectedComponentsWithStats((g<0.55).astype(np.uint8),8)
        for (y0,y1) in lines(g):
            comps=[dict(id=i,x=st[i][0],y=st[i][1],w=st[i][2],h=st[i][3]) for i in range(1,n_)
                   if st[i][4]>=4 and y0<=st[i][1]+st[i][3]/2<y1]
            if len(comps)<3: continue
            gs=[G for G in group(comps,frac=0.3)]
            bx=[bbox(G) for G in gs]; hs=np.array([b[3]-b[1] for b in bx]); bots=np.array([b[3] for b in bx])
            small=hs<=np.percentile(hs,40)*1.15
            if small.sum()<2: continue
            xh=float(np.median(hs[small])); base=float(np.median(bots[small]))
            if xh<12: continue
            key=int(round(xh))
            if key not in tm:
                tm[key]={(fn,n):render(fn,CHAR[n],xh) for fn in ('Bold','Regular') for n in NAMES}
            for G,b in zip(gs,bx):
                x0,yy0,x1,yy1=b
                if yy1-yy0<0.5*xh: continue
                m=np.isin(lab[yy0:yy1,x0:x1],[c['id'] for c in G])
                ink=(1-g[yy0:yy1,x0:x1])*m
                scores=sorted(((compare(ink,int(round(base-yy0)),t,tb),fn,n) for (fn,n),(t,tb) in tm[key].items()),reverse=True)
                s0,fn,n=scores[0]
                second=next(s for s in scores[1:] if s[2]!=n)[0]
                stats[1]+=1
                if fn!='Bold' or s0<0.8 or s0-second<0.04: continue
                stats[0]+=1
                P=3; X0_=max(x0-P,0); Y0_=max(yy0-P,0)
                ink2=((1-g[Y0_:yy1+P,X0_:x1+P])*np.pad(m,P)[Y0_-yy0+P:,X0_-x0+P:][:yy1+P-Y0_,:x1+P-X0_]*255).astype(np.uint8)
                # its size: as many points as make its x-height the bold's, at troff's 600 dpi scale
                k=1000*6/(36*R)            # font units per px per point
                pts=xh*k/XH_AVG
                occ=dict(ink=ink2,x0=X0_,y0=Y0_,X0=x0,name=n,conf=100,specimen=('v5',os.path.basename(path)))
                out.setdefault(('B',n),[]).append((occ,pts,base))
    if verbose: print(f'{stats[0]} of {stats[1]} letters recognised as bold')
    pickle.dump(out,open(cache,'wb'))
    return out
if __name__=='__main__':
    o=v5_occurrences(True)
    print(' '.join(f'{n}:{len(v)}' for (s,n),v in sorted(o.items())))
