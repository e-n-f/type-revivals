"""Which upright words are bold, by shape: each letter of a word is compared with the roman average (build/avg/R) and
with the bold of the manual's own specimens (tools/specimens.py: Table I and the troff tutorial), both at the
letter's size; a word is bold if its letters match the bold better.  Measures of stroke weight alone can't tell:
the copies' ink varies too much across a page.
    python3 tools/boldness.py   -> build/boldness.pkl  {word key: (mean difference, NCC bold, NCC roman)}"""
import os, sys, glob, pickle, collections, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, OCC, AVG
from names import gname
from fit import load
from average import place, X0, X1, YT, YB, R
from specimens import specimen_occurrences
STEP=8
LET='abcdefghiklmnopqrstuvwxyz'
def canvas_of(ink, x0, top):
    """an image in font units (1 unit per px, column 0 at x0, row 0 at top) on the comparison canvas"""
    W=int((X1-X0)/STEP); H=int((YT-YB)/STEP); k=1/STEP
    M=np.float32([[k,0,(x0-X0)/STEP],[0,k,(YT-top)/STEP]])
    return cv2.warpAffine(ink.astype(np.float32),M,(W,H),flags=cv2.INTER_AREA)
def ncc(a,b):
    a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
def templates(lsb):
    T={}
    sp=specimen_occurrences()
    for c in LET:
        z=np.load(os.path.join(AVG,'R',c+'.npz')); r=canvas_of(z['ink'].astype(np.float32),float(z['x0']),float(z['top']))
        items=sp.get(('B',c),[])
        if not items: continue
        ims=[place(o,p,lsb.get(('B',c),lsb.get(('R',c),0)),b,STEP) for o,p,b in items]
        ref=ims[0]; win=cv2.createHanningWindow((ref.shape[1],ref.shape[0]),cv2.CV_32F)
        al=[cv2.warpAffine(im,np.float32([[1,0,d[0]],[0,1,d[1]]]),(im.shape[1],im.shape[0])) for im in ims
            for d in [cv2.phaseCorrelate(im,ref,win)[0]]]
        T[c]=(r,np.mean(al,0))
    return T
def score(o, p, base, lb, T, win):
    c=o['name']; r,b=T[c]
    im=place(o,p,lb,base,STEP); s=[]
    for t in (b,r):
        (dx,dy),_=cv2.phaseCorrelate(im,t,win)
        if abs(dx)*STEP>80 or abs(dy)*STEP>80: return None
        s.append(ncc(cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(im.shape[1],im.shape[0])),t))
    return s[0]-s[1], s[0], s[1]
if __name__=='__main__':
    W,L,S=load(os.path.join(BUILD,'words.pkl'))
    F=pickle.load(open(os.path.join(BUILD,'fit.pkl'),'rb')); pts=F['pts']; lsb=F['lsb']
    T=templates(lsb); print('bold templates for',''.join(sorted(T)))
    win=None; out={}
    for f in sorted(glob.glob(os.path.join(OCC,'*.pkl'))):
        acc=collections.defaultdict(list)
        for o in pickle.load(open(f,'rb')):
            if 'ink' not in o or o['conf']<80 or o['name'] not in T: continue
            k=(o['vol'],o['page'],o['line']); key=k+(o['word'],)
            w=W.get(key)
            if k not in pts or k not in L or w is None or w['slant']>0.11: continue
            if win is None:
                r0=T[o['name']][0]; win=cv2.createHanningWindow((r0.shape[1],r0.shape[0]),cv2.CV_32F)
            v=score(o,pts[k],L[k]['base'],lsb.get(('R',o['name']),0),T,win)
            if v is not None: acc[key].append(v)
        for key,v in acc.items():
            if len(v)>=3: out[key]=tuple(float(x) for x in np.mean(v,0))   # (difference, NCC bold, NCC roman)
    pickle.dump(out,open(os.path.join(BUILD,'boldness.pkl'),'wb'))
    v=np.array(list(out.values())); print(len(v),'words')
    print('difference',np.histogram(v[:,0],bins=np.arange(-0.3,0.31,0.02))[0])
    print('NCC with the bold, of the words that match it better',np.histogram(v[v[:,0]>0.01,1],bins=np.arange(0.3,1.01,0.05)))
