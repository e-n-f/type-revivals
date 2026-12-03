"""Per line: x-height, baseline; per word: slant and stroke weight, from the harvested occurrences.
    python3 tools/words.py  -> build/words.pkl  (key (vol,page,line,word) -> features), lines.pkl"""
import glob, os, sys, pickle, collections, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import OCC, BUILD
XLET=set('acemnorsuvwxz')       # no ascender or descender
CAPS=set('ABDEFHIKLMNPRTUXZ')    # flat-topped capitals
def slant_score(ims, base):
    """the shear (dx per px up) that makes the word's vertical strokes sharpest"""
    best=None
    for sh in np.arange(-0.08,0.42,0.02):
        tot=0
        for im,top in ims:
            H,W=im.shape
            M=np.float32([[1,sh,-sh*(base-top)],[0,1,0]])   # x' = x + sh*(y - base) ; y rows from crop top
            w=cv2.warpAffine(im,M,(W+int(abs(sh)*H)+4,H))
            p=w.sum(0); tot+=(p*p).sum()
        if best is None or tot>best[0]: best=(tot,sh)
    return best[1]
def stroke(ims, base, xh):
    """the stems' weight over the x-height (or cap height): in each row of the band between 0.3 and 0.55 of it,
    the ink (grey, so to a fraction of a pixel) over the number of strokes the row crosses"""
    tot=0.0; nstr=0
    for im,top in ims:
        H=im.shape[0]
        for y in range(max(0,int(base-0.55*xh-top)),min(H,int(base-0.3*xh-top))):
            row=im[y]; b=row>0.5
            k=int(((b[1:]&~b[:-1]).sum())+b[0])
            if k: tot+=float(np.clip(row*1.15,0,1).sum()); nstr+=k
    return tot/nstr/xh if nstr else np.nan
def run(files):
    W={}; L={}
    for f in files:
        occ=pickle.load(open(f,'rb'))
        bylines=collections.defaultdict(list)
        for o in occ: bylines[(o['vol'],o['page'],o['line'])].append(o)
        for key,os_ in bylines.items():
            x=[o for o in os_ if o['name'] in XLET and o['conf']>=80]
            if len(x)>=5:
                base=np.median([o['Y1'] for o in x]); xh=np.median([o['Y1']-o['Y0'] for o in x if o['name'] in 'xvwz'] or [np.nan])
                if not np.isfinite(xh): xh=np.median([o['Y1']-o['Y0'] for o in x])*0.97
            else:
                # a line of capitals (a heading): its baseline and size from them
                cc=[o for o in os_ if o['name'] in CAPS and o['conf']>=80]
                if len(cc)<3: continue
                base=np.median([o['Y1'] for o in cc]); xh=np.median([o['Y1']-o['Y0'] for o in cc])/1.42
            L[key]=dict(base=base,xh=xh)
            bw=collections.defaultdict(list)
            for o in os_: bw[o['word']].append(o)
            caps=[o for o in os_ if o['name'] in CAPS and o['conf']>=80]
            cap=np.median([o['Y1']-o['Y0'] for o in caps]) if len(caps)>=2 else 1.42*xh
            for w,ws in bw.items():
                ims=[(o['ink'].astype(np.float32)/255,o['y0']) for o in ws if 'ink' in o and o['name'] in XLET]
                kind='x'; h=xh
                if len(ims)<2:
                    # a word of capitals: measured on its flat-topped capitals, against the cap height
                    ims=[(o['ink'].astype(np.float32)/255,o['y0']) for o in ws if 'ink' in o and o['name'] in CAPS]
                    kind='cap'; h=cap
                    if len(ims)<2: continue
                W[key+(w,)]=dict(slant=slant_score(ims,base),stroke=stroke(ims,base,h),n=len(ims),xh=xh,kind=kind,
                                 ab_it=np.mean([o['italic'] for o in ws]),text=''.join(o['name'] if len(o['name'])==1 else '|'+o['name']+'|' for o in sorted(ws,key=lambda o:o['X0'])))
    return W,L
if __name__=='__main__':
    files=sorted(glob.glob(os.path.join(OCC,'*.pkl')))
    if len(sys.argv)>1: files=[f for f in files if any(a in f for a in sys.argv[1:])]
    W,L=run(files)
    pickle.dump((W,L),open(os.path.join(BUILD,'words.pkl'),'wb'))
    s=np.array([w['slant'] for w in W.values()]); t=np.array([w['stroke'] for w in W.values()])
    print(len(W),'words')
    print('slant hist', np.histogram(s,bins=np.arange(-0.09,0.43,0.02))[0])
    print('stroke hist', np.histogram(t[np.isfinite(t)],bins=np.arange(0.05,0.5,0.02)))
