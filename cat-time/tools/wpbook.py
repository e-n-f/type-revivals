"""The glyphs of Table I as reprinted in the book Word Processing on the UNIX System (scans/wp-table1-*.png), in px.
    wp_glyphs() -> {style: {name: dict(ink, x0, top)}}  ink rows from top=baseline-relative y (px, y up)"""
import glob, os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from paths import SCANS
from segment import group, bbox
LC='abcdefghijklmnopqrstuvwxyz'; UC='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
FIG=['one','two','three','four','five','six','seven','eight','nine','zero']
PUNCT=['exclam','dollar','percent','parenleft','parenright','quoteleft','quoteright','asterisk','plus','hyphen','period','comma',
       'slash','colon','semicolon','equal','question','bracketleft','bracketright','bar']
SPEC=['bullet','square','emdash','hyphen.alt','rule','onequarter','onehalf','threequarters','f_i','f_l','f_f','f_f_i','f_f_l',
      'degree','dagger','minute','cent','registered','copyright']
def load(f):
    g=np.asarray(__import__('PIL.Image',fromlist=['Image']).open(f).convert('L'),np.float32)/255
    bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((41,41))),(0,0),25)
    return np.clip(g/np.maximum(bg,1e-3),0,1)
def rows(g):
    on=(g<0.5).sum(1)>2; out=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            out.append((i,j)); i=j
        else: i+=1
    return [r for r in out if r[1]-r[0]>15]
from widths import table
WID={'R':table('R'),'I':table('I'),'B':table('B')}
def line_glyphs(g, r, names, slant, st, gap, by_groups=False):
    """troff set the line from its widths (and Table I puts space between the non-alphanumerics), so each
    character has a window on the line.  The windows are fitted to the ink by scale and offset; each
    boundary between them is then moved to the thinnest column of ink nearby (letters touch, in the bold
    especially); a pixel belongs to the window that holds it once the italic is set upright, so an i or j
    keeps its dot"""
    y0,y1=max(r[0]-3,0),min(r[1]+3,g.shape[0])
    ink=np.clip(1-g[y0:y1],0,1); H,W=ink.shape; base=r[1]-y0
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    xu=xx-slant*(base-yy)                                   # x of every pixel with the italic set upright
    up=cv2.warpAffine((ink>0.45).astype(np.float32),np.float32([[1,-slant,slant*base],[0,1,0]]),(W,H),flags=cv2.WARP_INVERSE_MAP)
    prof=up.sum(0)
    w=np.array([WID[st][nm.split('.')[0]] for nm in names],float)
    pen=np.r_[0,np.cumsum(w+gap)][:-1]
    cols=np.nonzero(prof>0.5)[0]; lo,hi=cols[0],cols[-1]+1
    # scale and offset: the first window starts at the ink, the last ends at it
    sc=(hi-lo)/(pen[-1]+w[-1]); off=lo
    cuts=[lo]
    for i in range(1,len(names)):
        b=off+sc*pen[i]; rad=0.3*sc*min(w[i-1],w[i])
        a,z=int(max(b-rad,cuts[-1]+2)),int(min(b+rad,hi-1))
        c=a+int(np.argmin(prof[a:z+1])) if z>a else int(b)
        cuts.append(c)
    cuts.append(hi)
    # a connected piece of ink goes whole to the window that holds 65% of it (an italic f's tails overhang
    # their neighbours); only pieces where letters touch are split at the cuts
    win=np.searchsorted(np.array(cuts[1:-1])-0.5,xu,side='right')
    n_,lab=cv2.connectedComponents((ink>0.3).astype(np.uint8),connectivity=8)
    lab=cv2.dilate(lab.astype(np.float32),np.ones((3,3),np.uint8)).astype(np.int32)   # take the grey edges along
    owner=win.copy()
    for c in range(1,n_):
        sel=lab==c
        cnt=np.bincount(win[sel],minlength=len(names))
        if cnt.max()>=0.65*cnt.sum(): owner[sel]=int(np.argmax(cnt))
    if by_groups:
        # characters set apart (each a single group of pieces: punctuation, not fractions): each is a group of connected pieces whose (upright) extents overlap; where the
        # count of groups is right, they are the characters, in order
        k_,lab2,st2,_=cv2.connectedComponentsWithStats((ink>0.45).astype(np.uint8),connectivity=8)
        comps=[dict(id=i,x=int(st2[i][0]-slant*(base-(st2[i][1]+st2[i][3]/2))),y=st2[i][1],w=st2[i][2],h=st2[i][3])
               for i in range(1,k_) if st2[i][4]>=12]
        gs=group(comps,frac=0.3)
        # a character in separate pieces (the italic %): join the closest neighbours until the count is right
        while len(gs)>len(names):
            ext=[(min(c['x'] for c in G),max(c['x']+c['w'] for c in G)) for G in gs]
            k_=int(np.argmin([ext[i+1][0]-ext[i][1] for i in range(len(gs)-1)])); gs[k_:k_+2]=[gs[k_]+gs[k_+1]]
        if len(gs)!=len(names) and by_groups=='strict': return {}, sc     # not sure which is which: none of them
        if len(gs)==len(names):
            lab3=cv2.dilate(lab2.astype(np.float32),np.ones((3,3),np.uint8)).astype(np.int32)
            owner=np.full(ink.shape,-1)
            for i,G in enumerate(gs): owner[np.isin(lab3,[c['id'] for c in G])]=i
    out={}
    for i,nm in enumerate(names):
        m=(owner==i)&(ink>0.08)
        if (ink*m>0.5).sum()<15: continue
        ys,xs_=np.nonzero(m&(ink>0.45)); P=4
        Y0,Y1,X0,X1=max(ys.min()-P,0),min(ys.max()+1+P,H),max(xs_.min()-P,0),min(xs_.max()+1+P,W)
        out[nm]=dict(ink=(ink*m)[Y0:Y1,X0:X1],x0=X0,top=y0+Y0,base=y0+base,pen=off+sc*pen[i],sc=sc)
    return out, sc

SIT=set('acemnorsuvwxzABDEHIKLMNRTUXZ')|{'one','two','four','seven','exclam','percent','question','colon','period','bracketleft','onequarter','onehalf','threequarters','f_i','f_l','f_f','f_f_i','f_f_l','square','rule'}
def wp_glyphs():
    res={}
    for st,nm in (('R','roman'),('I','italic'),('B','bold')):
        f=os.path.join(SCANS,f'wp-table1-{nm}.png')
        g=load(f); R=rows(g); sl=0.2 if st=='I' else 0
        res[st]={}
        for r,names in zip(R[1:6],(list(LC),list(UC),FIG,PUNCT,SPEC)):
            o,k=line_glyphs(g,r,names,sl,st,9 if names in (PUNCT,SPEC) else 0,by_groups='prefer' if names is SPEC or names is PUNCT else False)
            for v in o.values(): v['line']=names[0]
            pass
            # the baseline: the median bottom of the glyphs that sit on it
            # the baseline: the median bottom of the characters that sit on it
            sit=[n for n in o if n in SIT]
            bots=[o[n]['top']+np.nonzero((o[n]['ink']>0.5).any(1))[0][-1]+1 for n in sit]
            if bots:
                b=float(np.median(bots))
                for n in o: o[n]['base']=b
            res[st].update(o)
    return res
if __name__=='__main__':
    R=wp_glyphs()
    for st in R: print(st,len(R[st]),sorted(R[st])[:8])
