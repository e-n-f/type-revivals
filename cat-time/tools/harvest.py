"""Cut every recognized character out of the MUNIX page scans (each page is downloaded, cut up and deleted).
    python3 tools/harvest.py VOLUME first last   -> build/occ/VOLUME_NNNN.pkl per page (about 3.5 MB each)"""
import sys, os, pickle, random, collections, subprocess, numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import IA, OCC as OUT, BUILD, VOLUMES
LIG={'fi':'f_i','fl':'f_l','ff':'f_f','ffi':'f_f_i','ffl':'f_f_l','ﬁ':'f_i','ﬂ':'f_l','ﬀ':'f_f','ﬃ':'f_f_i','ﬄ':'f_f_l'}
CAP=10**9   # keep every crop: the OCR does not flag bold, so nothing can be sampled by style
def keep_prob(vol):
    cache=os.path.join(BUILD,f'p_{vol}.pkl')
    if os.path.exists(cache): return pickle.load(open(cache,'rb'))
    cnt=collections.Counter()
    for v in VOLUMES:
        for p in pickle.load(open(os.path.join(IA,v+'.lines.pkl'),'rb')):
            for l in p:
                for c in l['chars']: cnt[(c['c'],c['italic'],c['bold'])]+=1
    pr={k:min(1.0,CAP/n) for k,n in cnt.items()}
    pickle.dump(pr,open(cache,'wb')); return pr
def fetch(vol, i):
    I=f'h42_PCS_MUNIX_{vol}'; P=f'PCS_MUNIX_{vol}'
    url=f'https://archive.org/download/{I}/{P}_jp2.zip/{P}_jp2%2F{P}_{i:04d}.jp2'
    tmp=os.path.join(BUILD,f'tmp_{vol}_{i}.jp2')
    for k in range(4):
        r=subprocess.run(['curl','-sSLf','--retry','3','-o',tmp,url])
        if r.returncode==0: break
    else: return None
    g=np.asarray(Image.open(tmp).convert('L'),np.float32)/255; os.remove(tmp); return g
def normalize(g):
    bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((31,31),np.uint8)),(0,0),15)
    return np.clip(g/np.maximum(bg,1e-3),0,1)
def page(vol, i, lines, pr):
    g=fetch(vol,i)
    if g is None: return None
    g=normalize(g); H,W=g.shape
    ink=(1-g)
    n,lab,st,_=cv2.connectedComponentsWithStats((g<0.55).astype(np.uint8),8)
    occ=[]; rnd=random.Random(i)
    for li,L in enumerate(lines):
        ch=L['chars']
        if not ch: continue
        y0=max(min(c['t'] for c in ch)-15,0); y1=min(max(c['b'] for c in ch)+15,H)
        x0=max(min(c['l'] for c in ch)-15,0); x1=min(max(c['r'] for c in ch)+15,W)
        sub=lab[y0:y1,x0:x1]; ids=np.unique(sub); ids=ids[ids>0]
        boxes=np.array([[c['l']-2,c['t']-2,c['r']+2,c['b']+2] for c in ch])
        owner=collections.defaultdict(set)    # char index -> component ids
        for cid in ids:
            cx,cy,cw,chh,ca=st[cid]
            if ca<6 or chh>0.2*H: continue
            ix=np.maximum(0,np.minimum(boxes[:,2],cx+cw)-np.maximum(boxes[:,0],cx))
            iy=np.maximum(0,np.minimum(boxes[:,3],cy+chh)-np.maximum(boxes[:,1],cy))
            frac=ix*iy/(cw*chh)
            hit=np.nonzero(frac>0.15)[0]
            if len(hit)==0 or frac.max()<0.5 and len(hit)<2: continue
            for k in hit: owner[k].add(cid)
        # groups of characters sharing components
        par=list(range(len(ch)))
        def f(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        comp2=collections.defaultdict(list)
        for k,cs in owner.items():
            for c in cs: comp2[c].append(k)
        for c,ks in comp2.items():
            for k in ks[1:]: par[f(k)]=f(ks[0])
        groups=collections.defaultdict(list)
        for k in owner: groups[f(k)].append(k)
        for ks in groups.values():
            ks=sorted(ks); text=''.join(ch[k]['c'] for k in ks)
            if len(set(ch[k]['word'] for k in ks))>1: continue
            name=text if len(ks)==1 and len(text)==1 else LIG.get(text)
            if name is None: continue
            cids=sorted(set().union(*[owner[k] for k in ks]))
            X0=min(st[c][0] for c in cids); Y0=min(st[c][1] for c in cids)
            X1=max(st[c][0]+st[c][2] for c in cids); Y1=max(st[c][1]+st[c][3] for c in cids)
            c0=ch[ks[0]]
            rec=dict(vol=vol,page=i,line=li,word=c0['word'],k=ks[0],name=name,X0=X0,Y0=Y0,X1=X1,Y1=Y1,
                     base=L['baseline'],italic=c0['italic'],bold=c0['bold'],fs=c0['fs'],conf=min(ch[k]['conf'] for k in ks))
            if rnd.random()<pr.get((c0['c'],c0['italic'],c0['bold']),1.0) or len(ks)>1:
                P=3; a0,b0,a1,b1=max(X0-P,0),max(Y0-P,0),min(X1+P,W),min(Y1+P,H)
                m=np.isin(lab[b0:b1,a0:a1],cids).astype(np.uint8)
                m=cv2.dilate(m,np.ones((3,3),np.uint8))
                rec['ink']=(np.clip(ink[b0:b1,a0:a1]*m,0,1)*255).round().astype(np.uint8); rec['x0']=a0; rec['y0']=b0
            occ.append(rec)
    return occ
if __name__=='__main__':
    vol=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3])
    P=pickle.load(open(os.path.join(IA,vol+'.lines.pkl'),'rb')); pr=keep_prob(vol)
    for i in range(a,min(b,len(P))):
        o=os.path.join(OUT,f'{vol}_{i:04d}.pkl')
        if os.path.exists(o): continue
        occ=page(vol,i,P[i],pr)
        if occ is None: print('failed',vol,i); continue
        pickle.dump(occ,open(o,'wb'))
