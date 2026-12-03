"""Assemble the averaged glyphs into fonts.
    python3 tools/build.py [R I B]  -> fonts/otf, fonts/ttf"""
import os, sys, json, pickle, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from paths import ROOT, AVG
import trace
from widths import table
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.cu2qu import curve_to_quadratic
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
OUT=os.environ.get('FONTS',os.path.join(ROOT,'fonts'))
VERSIONS={'R':'1.002','I':'1.002','B':'1.001'}
STYLE={'R':'Regular','I':'Italic','B':'Bold'}
FAMILY='Cat Time'
UNI={'space':0x20,'exclam':0x21,'dollar':0x24,'percent':0x25,'ampersand':0x26,'quoteright':0x2019,'parenleft':0x28,
 'parenright':0x29,'asterisk':0x2A,'plus':0x2B,'comma':0x2C,'hyphen':0x2D,'period':0x2E,'slash':0x2F,'colon':0x3A,
 'semicolon':0x3B,'equal':0x3D,'question':0x3F,'bracketleft':0x5B,'bracketright':0x5D,'quoteleft':0x2018,'bar':0x7C,
 'bullet':0x2022,'square':0x25A1,'emdash':0x2014,'rule':0x5F,'onequarter':0xBC,'onehalf':0xBD,'threequarters':0xBE,
 'minus':0x2212,'degree':0xB0,'dagger':0x2020,'minute':0x2032,'registered':0xAE,'copyright':0xA9,'cent':0xA2}
FIGS=['zero','one','two','three','four','five','six','seven','eight','nine']
for i,f in enumerate(FIGS): UNI[f]=0x30+i
for c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ': UNI[c]=ord(c)
EXTRA={0x27:'quoteright',0x60:'quoteleft',0xA0:'space'}   # troff's ' and ` are the closing and opening quotes
def glyph_image(st, n):
    """the averaged MUNIX glyph (font units, origin at troff's pen position), else the Word Processing book's.
    (the book's only for the roman Q, whose average comes out broken)"""
    f=os.path.join(AVG,st,n+'.npz')
    z=np.load(f) if os.path.exists(f) and not ((st,n) in PREFER_WP and n in WP.get(st,{})) else None
    if z is not None and z['ink'].astype(np.float32).max()<0.6: z=None   # samples too unlike each other to average
    if z is not None and int(z['n'])>=(MIN_N if st in WP_STYLES else 1): return z['ink'].astype(np.float32),float(z['x0']),float(z['top']),'munix',int(z['n'])
    g=WP.get(st,{}).get(n) if st in WP_STYLES else None
    if g is None:   # the few samples there are (the bold's capitals and special characters: the specimen pages)
        if z is not None: return z['ink'].astype(np.float32),float(z['x0']),float(z['top']),'munix',int(z['n'])
        return None
    k=1000/137.5                                           # font units per px of the book's screenshots
    ink=cv2.resize(g['ink'].astype(np.float32),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    cols=np.nonzero((ink>0.5).any(0))[0]
    # placed at the fitted side bearing where enough pairs measure it; else where troff put it in the book's line
    # (its pen position there), corrected by the style's offset between the book and the manuals; else centred
    w=table(st)[n]*1000/36; left=(w-(cols[-1]-cols[0]))/2
    if (st,n) in LSB and n in LSB_SURE.get(st,()): left=LSB[(st,n)]*1000/36
    elif 'pen' in g and g['line'] in BOOK_OFFSET[st]: left=(book_lsb(g)-BOOK_OFFSET[st][g['line']])*1000/36
    return ink, left-cols[0], (g['base']-g['top'])*k, 'wp', 1
def stemw(ink, base_row, xh):
    """median width of the ink runs between 0.3 and 0.55 of the x-height: the stems' weight"""
    ws=[]
    for r in range(ink.shape[0]):
        if 0.3*xh <= base_row-r <= 0.55*xh:
            b=ink[r]>0.5; d=np.diff(np.r_[0,b.astype(np.int8),0]); ws+=list(np.nonzero(d==-1)[0]-np.nonzero(d==1)[0])
    return np.median(ws) if ws else np.nan
def thin(ink, d):
    """the outline moved inwards by d font units (signed distance field of the 50% ink)"""
    m=ink>0.5
    din=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5); dout=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)
    sdf=cv2.GaussianBlur(din-dout,(0,0),1.0)
    return np.clip(0.5+(sdf-d),0,1).astype(np.float32)
def spread(st):
    """how far the MUNIX averages' ink lies outside the Word Processing book's, in font units: from the stems of
    n u h m, as a share of the x-height in each"""
    if st not in WP or 'x' not in WP[st]: return None
    xw=WP[st]['x']; wxh=xw['base']-(xw['top']+np.nonzero((xw['ink']>0.5).any(1))[0][0])
    z=np.load(os.path.join(AVG,st,'x.npz')); top=float(z['top'])
    mxh=top-np.nonzero((z['ink'].astype(np.float32)>0.5).any(1))[0][0]
    r=[]
    for c in 'nuhm':
        f=os.path.join(AVG,st,c+'.npz')
        if c not in WP[st] or not os.path.exists(f): continue
        g=WP[st][c]; a=np.load(f)['ink'].astype(np.float32)
        r.append(stemw(a,top,mxh)/mxh-stemw(g['ink'],g['base']-g['top'],wxh)/wxh)
    return float(np.median(r))*mxh/2, r
def draw(pen, contours, quad=False):
    R=lambda p:(round(p[0],1 if not quad else 0),round(p[1],1 if not quad else 0))
    for c in contours:
        pen.moveTo(R(c[0][1]))
        for s in c:
            if s[0]=='L': pen.lineTo(R(s[2]))
            elif quad:
                q=curve_to_quadratic([tuple(p) for p in s[1:]],0.5); pen.qCurveTo(*[R(p) for p in q[1:]])
            else: pen.curveTo(*[R(p) for p in s[2:]])
        pen.closePath()
def sit(st):
    """where the flat-bottomed lower case of the averages sits (their serifs' bottoms), font units"""
    v=[]
    for c in 'hiklmnrx':
        f=os.path.join(AVG,st,c+'.npz')
        if not os.path.exists(f): continue
        z=np.load(f)
        if int(z['n'])<MIN_N: continue
        rows=np.nonzero((z['ink'].astype(np.float32)>0.5).any(1))[0]; v.append(float(z['top'])-rows[-1])
    return float(np.median(v)) if v else None
SNAP=set('ABCDEFGHIKLMNOPRSTUVWXYZ')|{'zero','one','two','three','four','five','six','seven','eight','nine'}
def bottom(st, n):
    """the bottom of a glyph's ink in its average (font units), and its count"""
    f=os.path.join(AVG,st,n+'.npz')
    if not os.path.exists(f): return None, 0
    z=np.load(f); rows=np.nonzero((z['ink'].astype(np.float32)>0.5).any(1))[0]
    return (float(z['top'])-rows[-1]-1 if len(rows) else None), int(z['n'])
def ref_bottom(st):
    """where a style's flat-serifed glyphs sit: the median bottom of its well-sampled h i k l m n r"""
    v=[b for b,k in (bottom(st,c) for c in 'hiklmnr') if b is not None and k>=50]
    return float(np.median(v))
def overshoot(n):
    """how far below the flat glyphs a glyph reaches, from the roman where it is well sampled (round ones), else 0"""
    b,k=bottom('R',n)
    return b-REF['R'] if b is not None and k>=50 and n in 'CGOSJ0356893' else 0.0
REF={}
def outlines(st, d):
    W=table(st); G={}; adv={}; src={}
    # every style's averages on the roman's baseline (a style's few lines can put it a few units off)
    dy=0.0
    if st!='R' and sit(st) is not None: dy=sit('R')-sit(st)
    print(STYLE[st],'moved up %.0f units to the roman\'s baseline'%dy)
    for n,w in W.items():
        if n=='space': continue
        if n not in UNI and '_' not in n: continue
        g=glyph_image(st,n)
        if g is None: continue
        ink,x0,top,where,cnt=g
        if where=='munix':
            if n in SNAP and cnt<50:   # few samples: set on the baseline by the well-sampled roman (before thinning,
                rows=np.nonzero((ink>0.5).any(1))[0]          # as the references are measured)
                if len(rows): top+=REF[st]+overshoot(n)-(top-rows[-1]-1)-dy
            ink=thin(ink,d); top+=dy
        segs=trace.trace(ink)
        G[n]=[[(s[0],)+tuple((p[0]+x0,p[1]+top) for p in s[1:]) for s in c] for c in segs]
        adv[n]=int(round(w*1000/36)); src[n]=(where,cnt)
    # the book's glyphs sit on the book's baseline: set them on this font's, where its well-sampled n sits
    def ybounds(c):
        ys=[p[1] for s in c for p in s[1:]]; return min(ys)
    if 'n' in G:
        nb=min(ybounds(c) for c in G['n'])
        for n_,(where,_) in src.items():
            if where=='wp' and (n_ in SNAP or n_ in 'abdhiklmnprtuvwxz'):
                gb=min(ybounds(c) for c in G[n_]); dy_=nb+overshoot(n_)-gb
                G[n_]=[[(s[0],)+tuple((p[0],p[1]+dy_) for p in s[1:]) for s in c] for c in G[n_]]
    adv['space']=int(round(W['space']*1000/36)); G['space']=[]
    return G,adv,src
def font(st, otf=True, built=None):
    G,adv,src=built
    order=['.notdef']+sorted([n for n in G if n!='.notdef'],key=lambda n:(n not in UNI,n))
    G['.notdef']=[[('L',(50,0),(50,700)),('L',(50,700),(450,700)),('L',(450,700),(450,0)),('L',(450,0),(50,0))]]; adv['.notdef']=500
    style=STYLE[st]; ps=FAMILY.replace(' ','')+'-'+style; V=VERSIONS[st]
    fb=FontBuilder(1000,isTTF=not otf); fb.setupGlyphOrder(order)
    cmap={UNI[n]:n for n in order if n in UNI}
    for u,n in EXTRA.items():
        if n in G: cmap[u]=n
    fb.setupCharacterMap(cmap)
    if otf:
        cs={}
        for n in order:
            pen=T2CharStringPen(adv[n],None); draw(ReverseContourPen(pen),G[n]); cs[n]=pen.getCharString()
        fb.setupCFF(ps,{'FullName':f'{FAMILY} {style}','FamilyName':FAMILY,'Weight':style},cs,{})
    else:
        gl={}
        for n in order:
            pen=TTGlyphPen(None); draw(pen,G[n],quad=True); gl[n]=pen.glyph()
        fb.setupGlyf(gl)
    lsb={}
    for n in order:
        bp=BoundsPen(None); draw(bp,G[n],quad=not otf); lsb[n]=int(np.floor(bp.bounds[0])) if bp.bounds else 0
    fb.setupHorizontalMetrics({n:(adv[n],lsb[n]) for n in order})
    def bnd(n):
        bp=BoundsPen(None); draw(bp,G[n]); return bp.bounds
    xh=int(round(bnd('x')[3])); cap=int(round(bnd('H')[3]))
    asc,desc=800,-250
    fb.setupHorizontalHeader(ascent=asc,descent=desc,lineGap=200)
    bold=st=='B'; italic=st=='I'
    fb.setupNameTable({'familyName':FAMILY,'styleName':style,'uniqueFontIdentifier':f'{ps};{V}','fullName':f'{FAMILY} {style}',
        'psName':ps,'version':f'Version {V}',
        'copyright':'Traced from photocopies of troff documents set on the Graphic Systems C/A/T phototypesetter, in the PCS MUNIX manuals scanned by the Internet Archive.',
        'description':'A revival of the Times of the C/A/T phototypesetter, as used by troff in the 1970s.'})
    fs=(0x20 if bold else 0)|(0x01 if italic else 0)|(0x40 if st=='R' else 0)
    fb.setupOS2(sTypoAscender=asc,sTypoDescender=desc,sTypoLineGap=200,usWinAscent=1000,usWinDescent=330,sxHeight=xh,sCapHeight=cap,
                usWeightClass=700 if bold else 400,achVendID='NONE',fsType=0,fsSelection=fs)
    fb.setupPost(italicAngle=-ITALIC_ANGLE if italic else 0)
    if bold or italic: fb.font['head'].macStyle=(1 if bold else 0)|(2 if italic else 0)
    fb.font['head'].fontRevision=float(V)
    lig=[p for p in (('f','f','i'),('f','f','l'),('f','f'),('f','i'),('f','l')) if '_'.join(p) in G]
    addOpenTypeFeaturesFromString(fb.font,'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature liga { '+' '.join(f'sub {" ".join(p)} by {"_".join(p)};' for p in lig)+' } liga;\n')
    d=os.path.join(OUT,'otf' if otf else 'ttf'); os.makedirs(d,exist_ok=True)
    p=os.path.join(d,f'{ps}.{"otf" if otf else "ttf"}'); fb.save(p)
    if not otf:
        from ttfautohint import ttfautohint
        data=open(p,'rb').read()
        data=ttfautohint(in_buffer=data,default_script='latn',fallback_script='latn',hinting_range_min=8,hinting_range_max=50,increase_x_height=14)
        open(p,'wb').write(data)
    print('wrote',p,len(order),'glyphs')
ITALIC_ANGLE=11.3   # the median slant of the italic words (0.20)
MIN_N=8   # below this, the roman and italic take the book's glyph; the bold, with no other source, any real sample
def book_lsb(g):
    """the left side bearing (1/36 em) of a glyph in the book's Table I: its ink's left edge from troff's pen position"""
    cols=np.nonzero((g['ink']>0.5).any(0))[0]
    return (g['x0']+cols[0]-g['pen'])/g['sc']
def book_offset(st):
    """per line of the book's Table I: its side bearings less the manuals' fitted ones, over the glyphs of that line
    measured by at least 10 pairs (each line is placed by its own fit, so each has its own offset); None where the
    line has fewer than 3 such glyphs"""
    d={}
    for n,g in WP.get(st,{}).items():
        if 'pen' in g and F_.get('npairs',{}).get((st,n),0)>=10: d.setdefault(g['line'],[]).append(book_lsb(g)-LSB[(st,n)])
    return {l:float(np.median(v)) for l,v in d.items() if len(v)>=3}
WP_STYLES={'R','I'}   # the book's "bold" is overprinted roman (its \fB slot held a monospaced font): never used
PREFER_WP={('R','Q'),('R','f_f_l')}   # the roman Q and ffl average badly (Q's tail varies with the copies; ffl is rare)
F_=pickle.load(open(os.path.join(ROOT,'build','fit.pkl'),'rb')); LSB=F_['lsb']
# side bearings fitted from enough letter pairs to trust (at least 20)
BOOK_OFFSET={}
LSB_SURE={st:{n for (s,n),k in F_.get('npairs',{}).items() if s==st and k>=20} for st in 'RIB'}
SPREAD_FROM={'I':'R','B':'R'}   # the same copies' ink spread, in px, at the same sizes: the roman's measure is the surest
from wpbook import wp_glyphs
WP=wp_glyphs()
if __name__=='__main__':
    for s_ in WP_STYLES: BOOK_OFFSET[s_]=book_offset(s_)
    print('book side bearings less the fit, by line:',{k:{l:round(x,1) for l,x in v.items()} for k,v in BOOK_OFFSET.items()})
    for st in [a for a in sys.argv[1:] if a in 'RIB'] or ['R','I','B']:
        for s_ in 'RIB': REF[s_]=ref_bottom(s_)
        d,r=spread(SPREAD_FROM.get(st,st))
        print(STYLE[st],'MUNIX stems heavier by',' '.join('%.3f'%x for x in r),'of the x-height -> thinned %.1f units'%d)
        b=outlines(st,d)
        missing=[n for n in table(st) if n not in b[0] and (n in UNI or '_' in n)]
        print(STYLE[st],'missing:',missing)
        font(st,True,b); font(st,False,b)
