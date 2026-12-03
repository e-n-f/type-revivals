"""Average every occurrence of each glyph, placed in font units (1000 per em) by its line's point size, its
ink edge and the fitted side bearing, and aligned to the mean by phase correlation.
    python3 tools/average.py [R I B]  -> build/avg/<style>/<glyph>.npz (ink, x0, top, n)"""
import glob, os, pickle, collections, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from paths import OCC, BUILD, AVG
from names import gname
from fit import load, style_of, WID
R=600/432
CAP=500
X0,X1,YT,YB=-400,1400,1050,-450      # canvas in font units
def upp_of(pts): return 1000*6/(36*R*pts)
def place(o, pts, lsb, base, step):
    """the occurrence on the canvas at `step` font units per px"""
    upp=1000*6/(36*R*pts)              # font units per scan px
    ink=o['ink'].astype(np.float32)/255
    hi=np.percentile(ink[ink>0.2],90) if (ink>0.2).sum()>10 else 1.0
    ink=np.clip(ink/max(hi,0.3),0,1)
    x_of_col0=(o['x0']-o['X0'])*upp+lsb*1000/36
    y_of_row0=(base-o['y0'])*upp
    k=upp/step; W=int((X1-X0)/step); H=int((YT-YB)/step)
    M=np.float32([[k,0,(x_of_col0-X0)/step],[0,k,(YT-y_of_row0)/step]])
    return cv2.warpAffine(ink,M,(W,H),flags=cv2.INTER_CUBIC)
def collect(styles):
    W,L,ps=load(os.path.join(BUILD,'words.pkl'))
    F=pickle.load(open(os.path.join(BUILD,'fit.pkl'),'rb')); pts=F['pts']; lsb=F['lsb']; wst=F['wstyle']
    occ=collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(OCC,'*.pkl'))):
        for o in pickle.load(open(f,'rb')):
            if 'ink' not in o or o['conf']<80: continue
            k=o['vol'],o['page'],o['line']
            if k not in pts or k not in L: continue
            p=pts[k]
            if p<7.5 or p>40: continue         # any size the fit found (photo-reduced pages too): it sets the scale
            st=wst.get(k+(o['word'],)) or ps(k+(o['word'],))
            n=gname(o['name'])
            if st not in styles or n is None or (st,n) not in lsb: continue
            lst=occ[(st,n)]; lst.append((o,p,L[k]['base']))
            if len(lst)>2*CAP:                     # keep memory bounded: the sizes nearest 10 p
                lst.sort(key=lambda t:abs(t[1]-10)); del lst[CAP:]
    # Capitals of the wrong size: "UNIX" and other words in capitals are set two points smaller than the line
    # (\s-2), which the line's size doesn't know.  A capital whose height isn't the style's cap height (from H E T L
    # F P R B D, which such words rarely use) is left out.
    for st in styles:
        ref=[]
        for c in 'HETLFPRBD':
            for o,p,b in occ.get((st,c),[]): ref.append((o['Y1']-o['Y0'])*upp_of(p))
        if len(ref)<5: continue
        caph=float(np.median(ref))
        for c in 'ABCDEFGHIKLMNOPRSTUVWXYZ':
            it=occ.get((st,c))
            if not it: continue
            keep=[t for t in it if 0.93*caph<=(t[0]['Y1']-t[0]['Y0'])*upp_of(t[1])<=1.08*caph]
            if len(keep)<len(it): print(st,c,f'{len(it)-len(keep)} of {len(it)} not cap height ({caph:.0f}): left out',flush=True)
            occ[(st,c)]=keep
    # the manual's own font specimens (tools/specimens.py): its only sure bold capitals, figures and special characters
    from specimens import specimen_occurrences
    for (st,n),items in specimen_occurrences().items():
        if st in styles: occ[(st,n)].extend(items)
    return occ,lsb
def ncc(a,b):
    a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
def average(items, lsb, step_ref=2, cap=500):
    """two passes: align to the mean, drop the occurrences that don't look like it (misread characters, words
    put in the wrong style, damaged prints), align again and average"""
    items=sorted(items,key=lambda t:abs(t[1]-10))[:cap]    # the body size, 10 p, first
    ims=[place(o,p,lsb,b,step_ref) for o,p,b in items]
    ref=np.median(ims[:80],0)
    win=cv2.createHanningWindow((ref.shape[1],ref.shape[0]),cv2.CV_32F)
    for it in range(2):
        res=[]
        for im in ims:
            (dx,dy),_=cv2.phaseCorrelate(im,ref,win)
            if abs(dx)*step_ref>80 or abs(dy)*step_ref>80: res.append(None); continue
            sh=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(im.shape[1],im.shape[0]))
            res.append((dx,dy,ncc(sh,ref),sh))
        c=np.array([r[2] for r in res if r]); thr=min(max(np.median(c)-3*1.48*np.median(np.abs(c-np.median(c))),0.7),0.95*np.median(c))
        keep=[r is not None and r[2]>=thr for r in res]
        ref=np.mean([r[3] for r,k in zip(res,keep) if k],0)
    ok=[(t,r) for t,r,k in zip(items,res,keep) if k]
    mx=np.mean([r[0] for _,r in ok])*step_ref; my=np.mean([r[1] for _,r in ok])*step_ref
    acc=None
    for (o,p,b),r in ok:
        dx=r[0]*step_ref-mx; dy=r[1]*step_ref-my
        im=place(o,p,lsb+dx*36/1000,b,1)                    # the shift as a change of the side bearing
        im=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,dy]]),(im.shape[1],im.shape[0]))
        acc=im if acc is None else acc+im
    return acc/len(ok), len(ok), len(items)

if __name__=='__main__':
    styles=[a for a in sys.argv[1:] if a in 'RIB'] or ['R','I','B']
    only=[a for a in sys.argv[1:] if a not in 'RIB']
    occ,lsb=collect(styles)
    NPAIRS=pickle.load(open(os.path.join(BUILD,'fit.pkl'),'rb')).get('npairs',{})
    for (st,n),items in sorted(occ.items()):
        if only and n not in only: continue
        if len(items)<3 and not any('specimen' in o for o,_,_ in items): continue
        if (st,n) in lsb and NPAIRS.get((st,n),0)>=10: lb=lsb[(st,n)]
        else:   # no side bearing fitted, or from too few pairs (figures, rare capitals): the ink centred in troff's width
            spans=[(np.nonzero((o['ink']>127).any(0))[0][[0,-1]]@[-1,1]+1)/(R*p/6) for o,p,b in items]
            lb=(WID[st][n]-np.median(spans))/2
        img,cnt,tot=average(items,lb)
        d=os.path.join(AVG,st); os.makedirs(d,exist_ok=True)
        np.savez_compressed(os.path.join(d,n+'.npz'),ink=img.astype(np.float16),x0=X0,top=YT,n=cnt)
        print(st,n,cnt,'of',tot,flush=True)
