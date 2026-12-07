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
V5_MIN=10
CROPS=('v5','bsd','v5i')
CROP_SPREAD=14.0   # as in build.py
V5ONLY={}   # glyph -> (the MUNIX samples, the Fifth Edition's), for the check below
LIGNAMES={'f_i','f_l','f_f','f_f_i','f_f_l'}
FIGN={'zero','one','two','three','four','five','six','seven','eight','nine'}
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
    if o.get('specimen',(0,))[0] in CROPS:
        # the crops print about 14 units lighter than the MUNIX copies, whose spread ink the side bearings were
        # measured on: their ink edges lie that much inside, so they are placed that much right (vertically,
        # build.py raises each glyph by as much as its crops spare it in thinning)
        x_of_col0+=CROP_SPREAD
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
    # Italic and bold punctuation from the running text is mostly roman: troff switches back before the punctuation
    # after a word (\fIword\fP:).  It comes from the specimens alone, except the hyphen and slash, which stand
    # inside words and are in their style.
    for (st,n) in list(occ):
        if st in 'IB' and not (len(n)==1 and n.isalpha()) and n not in LIGNAMES and n not in FIGN and n not in ('hyphen','slash'): occ[(st,n)]=[]
    # the manual's own font specimens (tools/specimens.py): its only sure bold capitals, figures and special characters
    from specimens import specimen_occurrences
    if set(styles)&{'B','I'}:   # bold and italic from the user's crops of other manuals (tools/crops.py)
        from crops import crop_occurrences
        # where there are enough of its sharp prints, they alone: the MUNIX copies' blur fills the bold's small
        # counters (a, e)
        for k,items in crop_occurrences().items():
            if k[0] not in styles: continue
            if len(items)>=V5_MIN: V5ONLY[k]=(list(occ[k]),list(items)); occ[k]=list(items)
            else: occ[k].extend(items)
    for (st,n),items in specimen_occurrences().items():
        if st in styles: occ[(st,n)].extend(items)
    return occ,lsb
def ncc(a,b):
    a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
def shift_to(im, ref, win, step):
    """im moved onto ref by phase correlation: (moved image, dx, dy in px, NCC with ref)"""
    (dx,dy),_=cv2.phaseCorrelate(im,ref,win)
    if abs(dx)*step>120 or abs(dy)*step>120: dx=dy=0.0
    sh=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(im.shape[1],im.shape[0]))
    return sh,dx,dy,ncc(sh,ref)
def average(items, lsb, step_ref=2, cap=500):
    """Every sample is aligned to one sharp reference, not to a blurred mean (which, of a few samples, matches none of
    them): the manual's Table I print at 12 points if there is one, else the sample that best matches the others.
    Samples that then don't match the reference closely are left out (misread characters, words in the wrong style,
    damage); the rest are aligned again to their mean and averaged."""
    items=sorted(items,key=lambda t:abs(t[1]-10))[:cap]   # the body size, 10 p, first
    ims=[place(o,p,lsb,b,step_ref) for o,p,b in items]
    win=cv2.createHanningWindow((ims[0].shape[1],ims[0].shape[0]),cv2.CV_32F)
    t258=[i for i,(o,p,b) in enumerate(items) if o.get('specimen',(0,))[0]==258]
    if t258: r=t258[0]
    else:
        cand=list(range(min(len(ims),30)))
        score=[np.mean([shift_to(ims[j],ims[i],win,step_ref)[3] for j in cand if j!=i] or [0]) for i in cand]
        r=cand[int(np.argmax(score))]
    ref=ims[r]
    res=[shift_to(im,ref,win,step_ref) for im in ims]
    c=np.array([x[3] for x in res])
    keep=c>=max(0.75,min(0.9,np.median(c)-3*1.48*np.median(np.abs(c-np.median(c)))))
    keep[r]=True
    ref=np.mean([x[0] for x,k in zip(res,keep) if k],0)
    res=[shift_to(im,ref,win,step_ref) for im in ims]
    ok=[(t,x) for t,x,k in zip(items,res,keep) if k]
    mx=np.mean([x[1] for _,x in ok])*step_ref; my=np.mean([x[2] for _,x in ok])*step_ref
    acc=None
    for (o,p,b),x in ok:
        dx=x[1]*step_ref-mx; dy=x[2]*step_ref-my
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
        if (st,n) in lsb and NPAIRS.get((st,n),0)>=5 and n not in FIGN: lb=lsb[(st,n)]   # (the figures, all one width, centred)
        else:   # no side bearing fitted, or from too few pairs (figures, rare capitals): the ink centred in troff's width
            spans=[(np.nonzero((o['ink']>127).any(0))[0][[0,-1]]@[-1,1]+1)/(R*p/6) for o,p,b in items]
            lb=(WID[st][n]-np.median(spans))/2
        img,cnt,tot=average(items,lb)
        if (st,n) in V5ONLY:
            # The Fifth Edition's thin strokes sometimes break up (the bold g's lower loop). Where its average loses
            # a stroke that the MUNIX copies print solidly (away from its edges,
            # where the copies' spread lies; more than 1500 square units, a short length of stroke), both are averaged
            # together instead.
            mun,v5_=V5ONLY[(st,n)]
            # with the manual's own specimens, which are added after (the only sure prints of some glyphs)
            mun=mun+[t for t in items if 'specimen' in t[0] and t[0]['specimen'][0] not in CROPS]
            v5_=[t for t in items if t[0].get('specimen',(0,))[0] in CROPS]
            if mun:
                m,_,_=average(mun,lb)
                core=cv2.erode((m>0.85).astype(np.uint8),np.ones((31,31),np.uint8))>0
                lost=int((core&(img<0.3)).sum())
                if lost>20000:   # most of the glyph: the crops recognised as it don't agree (the bold 3); not used
                    print(st,n,f'the crops lose {lost} square units: the MUNIX samples alone',flush=True)
                    items=mun; img,cnt,tot=average(items,lb)
                elif lost>1500:
                    print(st,n,f'the Fifth Edition loses {lost} square units of solid stroke: averaged with the MUNIX copies',flush=True)
                    items=mun+v5_; img,cnt,tot=average(items,lb)
        d=os.path.join(AVG,st); os.makedirs(d,exist_ok=True)
        crop=float(np.mean([o.get('specimen',(0,))[0] in CROPS for o,_,_ in items]))   # the crops' share
        np.savez_compressed(os.path.join(d,n+'.npz'),ink=img.astype(np.float16),x0=X0,top=YT,n=cnt,crop=crop)
        print(st,n,cnt,'of',tot,flush=True)
