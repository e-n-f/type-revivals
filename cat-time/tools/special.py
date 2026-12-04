"""The C/A/T's special (mathematical) font, which troff falls back on for characters the Times fonts lack: averaged
from the book's Table I (scans/wp-table1-special.png, the sharpest print), Table II of the Nroff/Troff User's Manual
(MUNIX vol. 2A, pp. 259-260, one labelled print of each character, matched to the book's by shape) and, for the ASCII
characters, the MUNIX manuals' running text.
    python3 tools/special.py   -> build/avg/S/<glyph>.npz, as tools/average.py writes them"""
import os, sys, glob, pickle, re, collections, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, OCC, AVG, IA, SCANS, TROFF
from segment import group, bbox
from wpbook import load as wpload, rows
from average import average, R
# (glyph name, Unicode, the comment naming it in troff's ftS.c)
S=[('quotedbl',0x22,'"'),('numbersign',0x23,'#'),('less',0x3C,'<'),('greater',0x3E,'>'),('at',0x40,'@'),
   ('backslash',0x5C,'\\\\'),('asciicircum',0x5E,'^'),('underscore',0x5F,'_ underrule'),('braceleft',0x7B,'{'),
   ('braceright',0x7D,'}'),('asciitilde',0x7E,'~'),('section',0xA7,'section'),('acute',0xB4,'acute accent'),
   ('grave',0x2CB,'grave accent'),('slashlong',0x2215,'slash (longer)'),
   ('alpha',0x3B1,'alpha'),('beta',0x3B2,'beta'),('gamma',0x3B3,'gamma'),('delta',0x3B4,'delta'),('epsilon',0x3B5,'epsilon'),
   ('zeta',0x3B6,'zeta'),('eta',0x3B7,'eta'),('theta',0x3B8,'theta'),('iota',0x3B9,'iota'),('kappa',0x3BA,'kappa'),
   ('lambda',0x3BB,'lambda'),('mu',0x3BC,'mu'),('nu',0x3BD,'nu'),('xi',0x3BE,'xi'),('omicron',0x3BF,'omicron'),
   ('pi',0x3C0,'pi'),('rho',0x3C1,'rho'),('sigma',0x3C3,'sigma'),('tau',0x3C4,'tau'),('upsilon',0x3C5,'upsilon'),
   ('phi',0x3C6,'phi'),('chi',0x3C7,'chi'),('psi',0x3C8,'psi'),('omega',0x3C9,'omega'),('sigma1',0x3C2,'terminal sigma'),
   ('Gamma',0x393,'Gamma'),('Delta',0x394,'Delta'),('Theta',0x398,'Theta'),('Lambda',0x39B,'Lambda'),('Xi',0x39E,'Xi'),
   ('Pi',0x3A0,'Pi'),('Sigma',0x3A3,'Sigma'),('Upsilon',0x3A5,'Upsilon'),('Phi',0x3A6,'Phi'),('Psi',0x3A8,'Psi'),
   ('Omega',0x3A9,'Omega'),('radical',0x221A,'square root'),('radicalex',0xF8E5,'root en'),('greaterequal',0x2265,'>='),
   ('lessequal',0x2264,'<='),('equivalence',0x2261,'identically equal'),('similarequal',0x2243,'approx ='),
   ('similar',0x223C,'approximates'),('notequal',0x2260,'not equal'),('arrowright',0x2192,'right arrow'),
   ('arrowleft',0x2190,'left arrow'),('arrowup',0x2191,'up arrow'),('arrowdown',0x2193,'down arrow'),
   ('multiply',0xD7,'multiply'),('divide',0xF7,'divide'),('plusminus',0xB1,'plus-minus'),('union',0x222A,'cup (union)'),
   ('intersection',0x2229,'cap (intersection)'),('propersubset',0x2282,'subset of'),('propersuperset',0x2283,'superset of'),
   ('reflexsubset',0x2286,'improper subset'),('reflexsuperset',0x2287,'improper superset'),('infinity',0x221E,'infinity'),
   ('partialdiff',0x2202,'partial derivative'),('gradient',0x2207,'gradient'),('logicalnot',0xAC,'not'),
   ('integral',0x222B,'integral sign'),('proportional',0x221D,'proportional to'),('emptyset',0x2205,'empty set'),
   ('element',0x2208,'member of'),('daggerdbl',0x2021,'dbl dagger'),('handright',0x261E,'right hand'),
   ('handleft',0x261C,'left hand'),('bellsystem',0xF8E6,'bell system sign'),('circle',0x25CB,'circle'),
   ('bracelefttp',0x23A7,'left top (of big curly)'),('braceleftbt',0x23A9,'left bottom'),('bracerighttp',0x23AB,'right top'),
   ('bracerightbt',0x23AD,'right bot'),('braceleftmid',0x23A8,'left center of big curly bracket'),
   ('bracerightmid',0x23AC,'right center of big curly bracket'),('braceex',0x23AA,'bold vertical'),
   ('bracketleftbt',0x230A,'left floor (left bot of big sq bract)'),('bracketrightbt',0x230B,'right floor (rb of ")'),
   ('bracketlefttp',0x2308,'left ceiling (lt of ")'),('bracketrighttp',0x2309,'right ceiling (rt of ")')]
UNI={n:u for n,u,_ in S}
# the book's five lines, group by group (a tuple joins groups; None skips one)
BOOK=[['quotedbl',('quotedbl',),'acute','grave','asciicircum','asciitilde','slashlong','less','greater','braceleft',
       'braceright','numbersign','at',None,None,None,None,None],
      ['alpha','beta','gamma','delta','epsilon','zeta','eta','theta','iota','kappa','lambda','mu','nu','xi','omicron','pi',
       'rho','sigma','sigma1','upsilon','phi','chi','psi','omega'],
      ['Gamma','Delta','Theta','Lambda','Xi','Pi','Sigma','Upsilon','Phi','Psi','Omega'],
      ['radical',('radical',),'radicalex','greaterequal','lessequal','equivalence','similarequal','similar','notequal',
       'arrowright','arrowleft','arrowdown','multiply','divide','plusminus','union','intersection','propersubset',
       'propersuperset','reflexsubset','reflexsuperset','infinity','partialdiff'],
      ['section','gradient','logicalnot','integral',('integral',),'proportional','emptyset','element',None,'daggerdbl',
       'handright','handleft','bellsystem',None,'circle','bracelefttp','braceleftbt','bracerighttp','bracerightbt',
       'braceleftmid','bracerightmid','braceex','bracketleftbt','bracketrightbt','bracketlefttp','bracketrighttp']]
def width(name):
    """troff's width (1/36 em) from ftS.c (the right ceiling, not listed there, as the left)"""
    if name=='bracketrighttp': name='bracketlefttp'
    t=open(os.path.join(TROFF,'ftS.c')).read()
    key=[c for n,u,c in S if n==name][0]
    for m in re.finditer(r'(\d+)(?:\+0\d+)?,\s*/\*(.*?)\*/',t):
        if m.group(2).strip()==key and int(m.group(1))>0: return int(m.group(1))
def book():
    """the book's glyphs: {name: [(occurrence, point size, baseline)]}, sized by the roman's x-height"""
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from wpbook import wp_glyphs
    W=wp_glyphs()['R']
    def h(n): i=W[n]['ink']; r=np.nonzero((i>0.5).any(1))[0]; return r[-1]-r[0]+1
    upp=520/float(np.median([h(c) for c in 'xvwz']))     # font units per px, as build.py sizes the book's roman
    pts=1000*6/(36*R*upp)
    g=wpload(os.path.join(SCANS,'wp-table1-special.png')); RR=rows(g)[1:]
    out=collections.defaultdict(list)
    sit={0:['numbersign','at'],1:['alpha','iota','kappa','nu','omicron','pi','sigma','upsilon','omega'],2:None,
         3:['union','intersection','propersubset','propersuperset'],4:['gradient','element','circle']}
    for li,(r,names) in enumerate(zip(RR,BOOK)):
        y0,y1=max(r[0]-3,0),min(r[1]+3,g.shape[0])
        k,lab,st,_=cv2.connectedComponentsWithStats((g[y0:y1]<0.55).astype(np.uint8),8)
        comps=[dict(id=i,x=st[i][0],y=st[i][1],w=st[i][2],h=st[i][3]) for i in range(1,k) if st[i][4]>=15]
        gs=group(comps,frac=0.3)
        if len(gs)!=len(names): print('book line',li,len(gs),'groups, expected',len(names)); continue
        merged=[]
        for G,n in zip(gs,names):
            if isinstance(n,tuple): merged[-1][1].extend(G)
            else: merged.append([n,list(G)])
        bots={n:bbox(G)[3] for n,G in merged if n}
        base=float(np.median([bots[n] for n in (sit[li] or [n for n in bots])]))+y0
        for n,G in merged:
            if n is None: continue
            x0,yy0,x1,yy1=bbox(G); P=4
            ya,yb,xa,xb=max(yy0-P,0),min(yy1+P,lab.shape[0]),max(x0-P,0),min(x1+P,lab.shape[1])
            m=np.isin(lab[ya:yb,xa:xb],[c['id'] for c in G])
            m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
            ink=np.clip(1-g[y0+ya:y0+yb,xa:xb],0,1)*m
            out[n].append((dict(ink=(ink*255).astype(np.uint8),x0=xa,y0=y0+ya,X0=x0,name=n,conf=100,
                                specimen=('book',li)),pts,base))
    return out
DBG=[]
GREEK='abgdezyhiklmncoprstufxqw'
GNAMES=['alpha','beta','gamma','delta','epsilon','zeta','eta','theta','iota','kappa','lambda','mu','nu','xi','omicron',
        'pi','rho','sigma','tau','upsilon','phi','chi','psi','omega']
TROFFNAME=dict({'*'+c:n for c,n in zip(GREEK,GNAMES)},
    **{'*G':'Gamma','*D':'Delta','*H':'Theta','*L':'Lambda','*C':'Xi','*P':'Pi','*S':'Sigma','*U':'Upsilon','*F':'Phi',
       '*Q':'Psi','*W':'Omega','ts':'sigma1','sc':'section','aa':'acute','ga':'grave','ul':'underscore','sl':'slashlong',
       'sr':'radical','rn':'radicalex','>=':'greaterequal','<=':'lessequal','==':'equivalence','~=':'similarequal',
       'ap':'similar','!=':'notequal','->':'arrowright','<-':'arrowleft','ua':'arrowup','da':'arrowdown','mu':'multiply',
       'di':'divide','+-':'plusminus','cu':'union','ca':'intersection','sb':'propersubset','sp':'propersuperset',
       'ib':'reflexsubset','ip':'reflexsuperset','if':'infinity','pd':'partialdiff','gr':'gradient','no':'logicalnot',
       'is':'integral','pt':'proportional','es':'emptyset','mo':'element','dd':'daggerdbl','rh':'handright',
       'lh':'handleft','bs':'bellsystem','ci':'circle','lt':'bracelefttp','lb':'braceleftbt','rt':'bracerighttp',
       'rb':'bracerightbt','lk':'braceleftmid','rk':'bracerightmid','bv':'braceex','lf':'bracketleftbt',
       'rf':'bracketrightbt','lc':'bracketlefttp','rc':'bracketrighttp'})
def table2(templates):
    """Table II's prints (MUNIX vol. 2A pp. 259-260): the glyphs in the two Char columns, matched to the book's"""
    from harvest import fetch, normalize
    P=pickle.load(open(os.path.join(IA,'Programmers_Manual_Volume_2A.lines.pkl'),'rb'))
    F=pickle.load(open(os.path.join(BUILD,'fit.pkl'),'rb'))
    out=collections.defaultdict(list); n_ok=0
    for pg in (259,260):
        g=normalize(fetch('Programmers_Manual_Volume_2A',pg)); H,W=g.shape
        for li,L in enumerate(P[pg]):
            # each cell is an OCR line of its own: an Input Name cell starts with a backslash, and its character
            # stands to its left, in the Char column, on the same baseline
            ch=L['chars']
            if not ch or not ch[0]['c'].startswith('\\') or ch[0]['l']<0.1*W: continue
            nl=ch[0]['l']; base=float(L['baseline'])
            a0,a1=int(nl-0.075*W),int(nl-12); y0,y1=int(base-110),int(base+60)
            sub=(g[y0:y1,a0:a1]<0.55).astype(np.uint8)
            k,lab,st,cen=cv2.connectedComponentsWithStats(sub,8)
            # this row's ink only (rows are 95 px apart): pieces centred between 70 px above the baseline and 25 below
            ids=[i for i in range(1,k) if st[i][4]>=10 and st[i][0]>0 and st[i][0]+st[i][2]<a1-a0
                 and 110-70<=cen[i][1]<=110+25]
            if not ids: continue
            ys,xs=np.nonzero(np.isin(lab,ids)); X0,Y0,X1,Y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
            m=cv2.dilate(np.isin(lab[Y0:Y1,X0:X1],ids).astype(np.uint8),np.ones((3,3),np.uint8))>0
            ink=np.clip(1-g[y0+Y0:y0+Y1,a0+X0:a0+X1],0,1)*m
            pts=F['pts'].get(('Programmers_Manual_Volume_2A',pg,li),9.2)
            occ=dict(ink=(ink*255).astype(np.uint8),x0=a0+X0,y0=y0+Y0,X0=a0+X0,name='?',conf=100,specimen=('table2',pg))
            t=''.join(c['c'] for c in ch)
            nm=TROFFNAME.get(t[2:4]) if t.startswith('\\(') else None    # the troff name printed beside it
            best=None
            if nm in templates: best=nm if score(occ,pts,base,templates[nm])>0.5 else None
            elif nm: best=nm                                             # tau, the up arrow: not in the book's print
            DBG.append((pg,li,''.join(c['c'] for c in ch)[:6],ink.shape,best))
            if best: out[best].append((dict(occ,name=best),pts,base)); n_ok+=1
    print('Table II:',n_ok,'prints matched')
    return out
def score(occ, pts, base, t):
    from average import place, ncc
    im=place(occ,pts,0,base,8); win=cv2.createHanningWindow((t.shape[1],t.shape[0]),cv2.CV_32F)
    (dx,dy),_=cv2.phaseCorrelate(im,t,win)
    return ncc(cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(im.shape[1],im.shape[0])),t)
def match(occ, pts, base, templates):
    """the book glyph this print matches best, in shape and in place relative to the baseline; None if unclear"""
    from average import place, ncc
    im=place(occ,pts,0,base,8)
    sc=[]
    for n,t in templates.items():
        win=cv2.createHanningWindow((t.shape[1],t.shape[0]),cv2.CV_32F)
        (dx,dy),_=cv2.phaseCorrelate(im,t,win)
        if abs(dy)*8>80: continue                     # not at the same height on the line
        sh=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(im.shape[1],im.shape[0]))
        sc.append((ncc(sh,t),n))
    sc.sort(reverse=True)
    if sc and sc[0][0]>0.75 and (len(sc)<2 or sc[0][0]-sc[1][0]>0.05): return sc[0][1]
    return None
ASCII={'"':'quotedbl','#':'numbersign','<':'less','>':'greater','@':'at','\\':'backslash','^':'asciicircum',
       '{':'braceleft','}':'braceright','~':'asciitilde','_':'underscore'}
def text(cap=400):
    """the ASCII characters in the MUNIX manuals' running text (all on the special font, whatever the word's style)"""
    W,L=pickle.load(open(os.path.join(BUILD,'words.pkl'),'rb'))
    F=pickle.load(open(os.path.join(BUILD,'fit.pkl'),'rb')); pts=F['pts']
    out=collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(OCC,'*.pkl'))):
        for o in pickle.load(open(f,'rb')):
            n=ASCII.get(o['name'])
            if not n or 'ink' not in o or o['conf']<80: continue
            k=(o['vol'],o['page'],o['line'])
            if k not in pts or k not in L or len(out[n])>=cap: continue
            out[n].append((o,pts[k],L[k]['base']))
    return out
if __name__=='__main__':
    from average import place, X0, YT
    B=book()
    templates={n:place(v[0][0],v[0][1],0,v[0][2],8) for n,v in B.items()}
    T=table2(templates); X=text()
    # The screenshot of the book's special font is at a zoom of its own: its scale is set by the glyphs that also
    # have many prints in the MUNIX text (# < > { }), the height of their text average against the book's print
    def height(items):
        img,_,_=average(items,0); r=np.nonzero((img>0.5).any(1))[0]; return r[-1]-r[0]+1
    ks=[height(X[n])/height(B[n]) for n in ('numbersign','less','greater','braceleft','braceright') if n in B and len(X.get(n,[]))>=10]
    k=float(np.median(ks)); print('book special font scale x%.3f (%s)'%(k,' '.join('%.3f'%v for v in ks)))
    B={n:[(o,p/k,b) for o,p,b in v] for n,v in B.items()}
    d=os.path.join(AVG,'S'); os.makedirs(d,exist_ok=True)
    for n,u,_ in S:
        # the book's sharp print alone where there is one, except where the running text has at least 10 prints (the
        # copies' Table II prints, averaged in, made the book's letters heavy; a single text print can be misread)
        if B.get(n) and len(X.get(n,[]))<10: items=B[n]
        elif len(X.get(n,[]))>=10: items=B.get(n,[])+X[n]
        else: items=T.get(n,[])
        if not items: print('no print of',n); continue
        w=width(n)
        spans=[(np.nonzero((o['ink']>127).any(0))[0][[0,-1]]@[-1,1]+1)/(R*p/6) for o,p,b in items[:20]]
        lb=(w-np.median(spans))/2                       # centred in troff's width
        img,cnt,tot=average(items,lb)
        share=float(np.mean([o.get('specimen',('text',))[0]!='book' for o,_,_ in items]))   # the copies' share (thinned by it)
        np.savez_compressed(os.path.join(d,n+'.npz'),ink=img.astype(np.float16),x0=X0,top=YT,n=cnt,munix=share)
        if n=='arrowdown':   # the up arrow, which no print shows: the down arrow turned
            a=img[::-1,::-1]; rows_=np.nonzero((img>0.5).any(1))[0]; H=img.shape[0]
            # turned about the arrow's own middle, so it stays at the same height on the line
            mid=(rows_[0]+rows_[-1])/2; a=np.roll(a,int(round(2*mid-(H-1))),0)
            cols=np.nonzero((img>0.5).any(0))[0]; a=np.roll(a,int(round((cols[0]+cols[-1])-(img.shape[1]-1))),1)
            np.savez_compressed(os.path.join(d,'arrowup.npz'),ink=a.astype(np.float16),x0=X0,top=YT,n=cnt,munix=share)
        print(n,cnt,'of',tot,'(book %d, Table II %d, text %d)'%(len(B.get(n,[])),len(T.get(n,[])),len(X.get(n,[]))),flush=True)
