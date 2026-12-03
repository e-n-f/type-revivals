"""Scale of every line and the side bearings of every glyph, from the troff widths.
Within a word, troff sets each character at the previous one's position plus its width,
round(w * pts / 6) device units of 1/432 inch.  So the ink's left edges of two neighbours differ by
    r * round(w_a * pts/6) + r * pts/6 * (lsb_b - lsb_a)          (r: scan px per device unit)
with lsb in 1/36 em.  Least squares over all pairs gives each line's point size and each glyph's lsb.
    python3 tools/fit.py -> build/fit.pkl"""
import glob, os, pickle, collections, numpy as np, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from paths import OCC, BUILD
from names import gname
from widths import table
WID={s:table(f) for s,f in (('R','R'),('I','I'),('B','B'))}
SYM=set('HIOXlionuvwxAMTUVWYoz')|{'zero','eight'}
def style_of(w, page_stroke):
    if w is None: return None
    if w['slant']>0.11: return 'I'
    return 'R'
BOLD_DIFF, BOLD_NCC = 0.015, 0.955   # set from words checked by eye: real bold matches its specimens at 0.96-0.98
def is_bold(v):
    return v[0]>BOLD_DIFF and v[1]>=BOLD_NCC
class Styles:
    """each word's style: from its own slant and weight, or, for a word without two x-height letters to measure
    (figures, capitals), its line's, where at least 80% of the line's measured words agree"""
    def __init__(self, W):
        self.W=W
        ps=collections.defaultdict(list)
        for k,w in W.items():
            if w['slant']<=0.11 and np.isfinite(w['stroke']): ps[k[:2]].append(w['stroke'])
        self.ps={k:np.median(v) for k,v in ps.items()}
        votes=collections.defaultdict(collections.Counter)
        for k,w in W.items(): votes[k[:3]][style_of(w,self.ps.get(k[:2],0.2))]+=w['n']
        self.line={}
        for k,c in votes.items():
            s,n=c.most_common(1)[0]
            if n>=0.8*sum(c.values()) and sum(c.values())>=6: self.line[k]=s
    def __call__(self, key):
        w=self.W.get(key)
        if w is not None: return style_of(w,self.ps.get(key[:2],0.2))
        return self.line.get(key[:3])
def load(Wf):
    W,L=pickle.load(open(Wf,'rb'))
    return W,L,Styles(W)
def pairs(files, W, L, ps):
    P=[]   # (line key, style, a, b, dX, X0a, X1a, X0b, X1b)
    for f in files:
        occ=pickle.load(open(f,'rb'))
        byw=collections.defaultdict(list)
        for o in occ: byw[(o['vol'],o['page'],o['line'],o['word'])].append(o)
        for key,ws in byw.items():
            if key[:3] not in L: continue
            st=ps(key)
            if st is None: continue
            ws=sorted(ws,key=lambda o:o['X0'])
            # every character of the word must have been cut out, or neighbours are not neighbours
            ks=[o['k'] for o in ws]
            for a,b in zip(ws,ws[1:]):
                na,nb=gname(a['name']),gname(b['name'])
                if na is None or nb is None or any(x not in WID[t] for x in (na,nb) for t in 'RIB'): continue
                span=b['k']-a['k']; la=len(a['name'].split('_')) if '_' in a['name'] else 1
                if span!=la: continue           # something between them was not cut out
                if min(a['conf'],b['conf'])<70: continue
                P.append((key[:3],st,na,nb,b['X0']-a['X0'],a['X1']-a['X0'],b['X1']-b['X0'],key))
    return P
def solve(P, L, r=600/432):
    lines=sorted(set(p[0] for p in P)); li={k:i for i,k in enumerate(lines)}
    # 1. each line's point size, with lsb = 0: dX ~ r*pts/6*w_a
    num=collections.defaultdict(float); den=collections.defaultdict(float)
    for k,st,a,b,dx,wa,wb,_ in P:
        w=WID[st][a]; num[k]+=dx*w; den[k]+=w*w
    pts={k:6*num[k]/den[k]/r for k in num if den[k]>0 and num[k]>0}
    P=[p for p in P if p[0] in pts]
    for it in range(3):
        # 2. lsb per (style, glyph), given each line's size
        G=sorted(set((p[1],p[2]) for p in P)|set((p[1],p[3]) for p in P)); gi={g:i for i,g in enumerate(G)}
        rows=[];y=[];wts=[]
        for k,st,a,b,dx,wa,wb,_ in P:
            s=pts[k]; e=r*s/6
            row=np.zeros(len(G)); row[gi[(st,b)]]+=1; row[gi[(st,a)]]-=1
            rows.append(row); y.append(dx/e-round(WID[st][a]*s/6)*6/s); wts.append(1.0)
        # gauge: symmetric glyphs sit in the middle of their width
        inkw=collections.defaultdict(list)
        for k,st,a,b,dx,wa,wb,_ in P:
            e=r*pts[k]/6; inkw[(st,a)].append(wa/e); inkw[(st,b)].append(wb/e)
        for g in G:
            if g[1] in SYM:
                row=np.zeros(len(G)); row[gi[g]]=1; rows.append(row); y.append((WID[g[0]][g[1]]-np.median(inkw[g]))/2); wts.append(3.0)
        A=np.array(rows); y=np.array(y); w=np.array(wts)
        for rr in range(3):
            x=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0]
            res=A@x-y; n=len(P); mad=np.median(np.abs(res[:n]))+1e-6
            w[:n]=np.where(np.abs(res[:n])>5*1.48*mad,0,1)
        lsb={g:x[gi[g]] for g in G}
        # 3. each line's size again, with the lsb
        num=collections.defaultdict(float); den=collections.defaultdict(float)
        for (k,st,a,b,dx,wa,wb,_),ww in zip(P,w[:len(P)]):
            if not ww: continue
            v=WID[st][a]+lsb[(st,b)]-lsb[(st,a)]; num[k]+=dx*v; den[k]+=v*v
        new={k:6*num[k]/den[k]/r for k in num if den[k]>0 and num[k]>0}
        pts={k:new.get(k,v) for k,v in pts.items()}
    # a line's size is only as sure as the pairs that measure it
    cnt=collections.Counter(p[0] for p in P)
    pts={k:v for k,v in pts.items() if cnt[k]>=10}
    rms=np.sqrt(np.mean(res[:len(P)][w[:len(P)]>0]**2))
    return pts,lsb,rms,inkw
def restyle(P, pts, lsb, r=600/432):
    """Each word's style by its widths: troff placed its letters by one of the three width tables, and they differ
    (bold i l 12 against 10, k 23 against 20, s 17 against 15 ...).  With the line's size known, the table whose
    widths (and side bearings) place the word's letters best is the word's style; kept where it fits clearly
    better than the next best (half the squared error or less) over at least three pairs."""
    sse=collections.defaultdict(lambda: np.zeros(3)); n=collections.Counter()
    for k,st,a,b,dx,wa,wb,key in P:
        if k not in pts: continue
        s=pts[k]; e=r*s/6
        for i,t in enumerate('RIB'):
            pred=e*(round(WID[t][a]*s/6)*6/s+lsb.get((t,b),0)-lsb.get((t,a),0))
            sse[key][i]+=(dx-pred)**2
        n[key]+=1
    out={}
    for key,v in sse.items():
        if n[key]<3: continue
        o=np.argsort(v)
        if v[o[0]]<=0.5*v[o[1]]: out[key]='RIB'[o[0]]
    return out
if __name__=='__main__':
    files=sorted(glob.glob(os.path.join(OCC,'*.pkl')))
    W,L,ps=load(os.path.join(BUILD,'words.pkl'))
    P=pairs(files,W,L,ps); print(len(P),'pairs', collections.Counter(p[1] for p in P))
    pts,lsb,rms,inkw=solve(P,L)
    # the words' styles from their widths; then the side bearings again with every word in its style
    ws=restyle(P,pts,lsb)
    # bold only by shape (tools/boldness.py): the letters must match the bold of the manual's own specimens
    # better than the roman, and closely (a page in another face matches neither)
    BOLD=pickle.load(open(os.path.join(BUILD,'boldness.pkl'),'rb')) if os.path.exists(os.path.join(BUILD,'boldness.pkl')) else {}
    for key,v in list(ws.items()):
        w=W.get(key)
        if v=='B': ws[key]='R'
        if v=='I' and w is not None and w['slant']<=0.11: ws[key]='R'
        if v!='I' and w is not None and w['slant']>0.11: ws[key]='I'
    for key,v in BOLD.items():
        if is_bold(v): ws[key]='B'
    def agree(key,st):
        v=ws.get(key); return v if v is not None else st
    print('styles by width:',collections.Counter(ws.values()),' changed:',sum(ws.get(p[7],p[1])!=p[1] for p in P),'pairs')
    P=[(k,agree(key,st),a,b,dx,wa,wb,key) for k,st,a,b,dx,wa,wb,key in P]
    pts,lsb,rms,inkw=solve(P,L)
    npairs=collections.Counter()
    for p in P:
        if p[0] in pts: npairs[(p[1],p[2])]+=1; npairs[(p[1],p[3])]+=1
    pickle.dump(dict(pts=pts,lsb=lsb,inkw={k:np.median(v) for k,v in inkw.items()},wstyle=ws,npairs=dict(npairs)),open(os.path.join(BUILD,'fit.pkl'),'wb'))
    v=np.array(list(pts.values()))
    print('rms %.2f units (1/36 em)'%rms)
    print('point sizes:',np.histogram(v,bins=np.arange(5.75,16.3,0.25)))
