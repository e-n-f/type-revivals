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
VERSIONS={'R':'1.013','I':'1.016','B':'1.017'}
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
    need=(MIN_N if (n.isalpha() and len(n)==1) or n in FIGNAMES else MIN_N_OTHER) if st in WP_STYLES else 1
    if z is not None and int(z['n'])>=need:
        CROPSHARE[(st,n)]=float(z['crop']) if 'crop' in z else 0.0
        return z['ink'].astype(np.float32),float(z['x0']),float(z['top']),'munix',int(z['n'])
    g=WP.get(st,{}).get(n) if st in WP_STYLES else None
    if g is None:   # the few samples there are (the bold's capitals and special characters: the specimen pages)
        if z is not None: return z['ink'].astype(np.float32),float(z['x0']),float(z['top']),'munix',int(z['n'])
        return None
    k=book_scale(st)                                       # font units per px of the book's screenshots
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
TOPCAPS=set('BDEFHIJKLMNPRTUVWXYZ')            # flat-topped capitals: their tops on the cap height
BOTTOMS=set('ACGOQS')|{'zero','one','two','three','four','five','six','seven','eight','nine'}   # by their bottoms
LIGS={'f_i','f_l','f_f','f_f_i','f_f_l'}
OVER={}                                          # each glyph's bottom less the baseline, in the roman (built first)
def ext(c, xfrac=None):
    pts=[p for s in c for p in s[1:]]
    if xfrac is not None:
        x0=min(p[0] for p in pts); x1=max(p[0] for p in pts); pts=[p for p in pts if p[0]>=x1-xfrac*(x1-x0)]
    ys=[p[1] for p in pts]; return min(ys),max(ys)
def gext(contours, xfrac=None):
    e=[ext(c,xfrac) for c in contours]; e=[x for x in e if x]; return min(a for a,_ in e),max(b for _,b in e)
def shift(contours, dy): return [[(s[0],)+tuple((p[0],p[1]+dy) for p in s[1:]) for s in c] for c in contours]
def align(st, G, src={}):
    resize(st, G, src)
    fig_heights(st, G)
    _align(st, G, src)
    if 'Q' in G and 'O' in G and G['Q']:     # the Q's bowl as high as the O
        G['Q']=shift(G['Q'],gext(G['O'])[1]-gext(G['Q'])[1])
    # the ligatures start where the f does (they begin with its shape): their left edges on the single f's
    def xmin(cs): return min(p[0] for c in cs for s in c for p in s[1:])
    for n in LIGS:
        if G.get(n) and G.get('f'):
            dx=xmin(G['f'])-xmin(G[n]); G[n]=[[(s[0],)+tuple((p[0]+dx,p[1]) for p in s[1:]) for s in c] for c in G[n]]
    # the italic ligatures by their tops, as high as the f's; the upright ones on the baseline
    fhi=gext(G['f'])[1]
    for n in LIGS:
        if n not in G or not G[n]: continue
        hi=gext(G[n])[1]
        if st=='I': G[n]=shift(G[n],fhi-hi)   # the italic ligature's f (which descends) as high as the single f
        else: G[n]=shift(G[n],gext(G['n'])[0]-gext(G[n])[0])   # upright: on the baseline
def scale_glyph(c, k, base, kx=None):
    """a glyph scaled by k (horizontally by kx, if given) about its ink's horizontal centre and the baseline"""
    kx=k if kx is None else kx
    xs=[p[0] for cc in c for s in cc for p in s[1:]]; cx=(min(xs)+max(xs))/2
    return [[(s[0],)+tuple((cx+(p[0]-cx)*kx,base+(p[1]-base)*k) for p in s[1:]) for s in cc] for cc in c]
def resize(st, G, src={}):
    """The italic's lower case and the whole bold come out smaller than the roman's, against the manual and the book,
    which set the three at one size (the italic's x-height 0.96-1.01 of the roman's, the bold's 1.00-1.07 and its
    capitals 1.00-1.03): their averages took their scale from fewer samples.  Scaled to XH_RATIO of the roman's
    x-height, the italic's lower case (and ligatures) and the whole bold."""
    base=gext(G['n'])[0]
    xh=float(np.median([gext(G[c])[1] for c in 'vwxz' if c in G]))-base
    cap=float(np.median([gext(G[c])[1] for c in 'EFHILTZ' if c in G]))-base
    FIGN={'zero','one','two','three','four','five','six','seven','eight','nine'}
    if st=='R':
        XH_R[0]=xh; CAP_R[0]=cap
        for n in FIGN:
            if G.get(n): lo,hi=gext(G[n]); FIGH[n]=hi-lo
        # the 4's thin apex blurs away in the averages, leaving it 30 units short: as tall as the 1
        if G.get('four') and 'one' in FIGH:
            lo,hi=gext(G['four']); G['four']=scale_glyph(G['four'],FIGH['one']/(hi-lo),lo,1.0); FIGH['four']=FIGH['one']
        return
    k=XH_R[0]*XH_RATIO[st]/xh
    kc=CAP_R[0]*CAP_RATIO[st]/cap if st in CAP_RATIO else None
    print(STYLE[st],'lower case scaled by %.3f to %.2f of the roman\'s x-height'%(k,XH_RATIO[st])+
          (', capitals and figures by %.3f to %.2f of its cap height'%(kc,CAP_RATIO[st]) if kc else ''))
    for n,c in list(G.items()):
        if not c: continue
        if src.get(n,('munix',))[0]=='wp': continue    # the book's glyphs are already at their size
        if kc and ((len(n)==1 and n.isupper()) or n in FIGN): G[n]=scale_glyph(c,kc,base)
        # the italic's widths already match its printed ink (as the roman's do): only its height is short
        elif st=='B' or (len(n)==1 and n.islower()) or n in LIGS: G[n]=scale_glyph(c,k,base,1.0 if st=='I' else None)
    # each flat-topped capital exactly the cap height, standing on the baseline (from few samples or the book, they
    # came out 0-25 units short, and set by their tops, floated above the line: the italic B P R)
    capt=CAP_R[0]*CAP_RATIO.get(st,1.0)
    for n in TOPCAPS:
        if G.get(n):
            lo,hi=gext(G[n]); G[n]=shift(scale_glyph(G[n],capt/(hi-lo),lo,1.0),base-lo)
XH_R=[None]
VC={}
VCENTRED=['bullet','hyphen','minus','plus','equal','emdash','asterisk','degree','square']
CENTRED=['exclam','question','dollar','hyphen','minus','plus','equal','emdash','bullet','square','asterisk','dagger','degree','cent','registered','copyright','percent']
XH_RATIO={'I':0.975,'B':1.03}
CAP_RATIO={'B':1.02,'I':1.01}
CAP_R=[None]
def fig_heights(st, G):
    """each figure as tall as the roman's, in proportion to the cap heights (a few samples can make one tall:
    the bold 8)"""
    if st=='R' or not FIGH: return
    base=gext(G['n'])[0]; cap=float(np.median([gext(G[c])[1] for c in 'EFHILTZ' if c in G]))-base
    for n,h in FIGH.items():
        if not G.get(n): continue
        lo,hi=gext(G[n]); G[n]=scale_glyph(G[n],h*cap/CAP_R[0]/(hi-lo),lo,1.0)
FIGH={}
def _align(st, G, src={}):
    """Every capital, figure and ligature set on one line: the baseline where the well-sampled n sits, the cap
    height that of the flat capitals' own heights.  Averages of few or scattered samples, and the book's glyphs,
    were placed a few to tens of units off."""
    base=gext(G['n'])[0]
    caph=float(np.median([gext(G[c])[1]-gext(G[c])[0] for c in 'EFHILTZ' if c in G]))
    xh=float(np.median([gext(G[c])[1] for c in 'vwxz' if c in G]))
    for n,c in list(G.items()):
        if not c: continue
        lo,hi=gext(c)
        if st=='R' and n in BOTTOMS: OVER[n]=lo-base
        if n in TOPCAPS: G[n]=shift(c,base+caph-hi)
        elif n=='Q': pass                                    # after the O (below): its tail's length varies
        elif n in BOTTOMS: G[n]=shift(c,base+(OVER.get(n,0.0) if n in 'CGOS0356893' else 0.0)-lo)
        elif n in LIGS: pass                                  # after the f (below)
        elif len(n)==1 and n.islower():
            # lower case from few samples or from the book: descenders by their tops on the x-height, the rest by
            # their bottoms, each with the roman's overshoot (well sampled lower case is left as averaged)
            if st=='R': OVER['lc_bot',n]=lo-base; OVER['lc_top',n]=hi-xh
            where,cnt=src.get(n,('munix',999))
            if where=='munix' and cnt>=50: continue
            if st=='R' and n=='f': OVER['f-l']=hi-gext(G['l'])[1]
            if n=='f' and st=='I':     # the italic f descends: its top, as far above the l's as in the roman
                G[n]=shift(c,gext(G['l'])[1]+OVER.get('f-l',0.0)-hi)
            elif n in 'gjpqy': G[n]=shift(c,xh+OVER.get(('lc_top',n),0.0)-hi)
            else: G[n]=shift(c,base+OVER.get(('lc_bot',n),0.0)-lo)
SIT_OTHER={'exclam','question','percent','ampersand','f_i','f_l','f_f','f_f_i','f_f_l','onequarter','onehalf','threequarters','square'}
STEMMED=('i','l','j')
REFSTEM={}; XH_UNITS={}
def ref_stems(st):
    """the stem weight of a style's n h m u averages (plus what their crops are spared in thinning), for the one-stem
    letters to match"""
    v=[]; xh=None
    zx=os.path.join(AVG,st,'x.npz')
    if os.path.exists(zx):
        z=np.load(zx); r=np.nonzero((z['ink'].astype(np.float32)>0.5).any(1))[0]; xh=float(r[-1]-r[0]+1); XH_UNITS[st]=xh
    for c in 'nhmu':
        f=os.path.join(AVG,st,c+'.npz')
        if os.path.exists(f):
            z=np.load(f); share=float(z['crop']) if 'crop' in z else 0.0
            v.append(stemw(z['ink'].astype(np.float32),float(z['top']),xh or 458)+2*CROP_SPREAD*share)
    if v:
        for n in STEMMED: REFSTEM[(st,n)]=float(np.median(v))
def special(G, adv, src, d):
    """the special font's glyphs (tools/special.py), which troff fell back on whatever font was current: the same
    upright outlines in every style, at troff's special-font widths; the copies' prints thinned as the rest, the
    book's not"""
    from special import S as SPEC, width as swidth
    for n,u,_ in SPEC:
        f=os.path.join(AVG,'S',n+'.npz')
        if n in G or not os.path.exists(f): continue
        z=np.load(f); ink=z['ink'].astype(np.float32)
        ink=thin(ink,d*float(z['munix']))
        segs=trace.trace(ink); x0=float(z['x0']); top=float(z['top'])
        G[n]=[[(s[0],)+tuple((p[0]+x0,p[1]+top) for p in s[1:]) for s in c] for c in segs]
        adv[n]=int(round(swidth(n)*1000/36)); src[n]=('special',int(z['n']))
        UNI.setdefault(n,u)
    # the tau, from Table II's single 9.2-point print alone (the book's table lacks it), heavier and placed high: set
    # on the line at the pi's height, and thinned as much more as the copies' small sizes thicken (8 units)
    if G.get('tau') and G.get('pi') and src.get('tau',('',))[0]=='special':
        z=np.load(os.path.join(AVG,'S','tau.npz')); ink=thin(z['ink'].astype(np.float32),d+8)
        segs=trace.trace(ink); G['tau']=[[(s[0],)+tuple((p[0]+float(z['x0']),p[1]+float(z['top'])) for p in s[1:]) for s in c] for c in segs]
        lo,hi=gext(G['tau']); plo,phi=gext(G['pi'])
        G['tau']=shift(scale_glyph(G['tau'],(phi-plo)/(hi-lo),lo,1.0),plo-lo)
def outlines(st, d):
    ref_stems(st)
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
            # the crops of other manuals print about 14 units lighter than the MUNIX copies (stems of n m u o e, in
            # all three sources): thinned less, by their share of the samples
            share=CROPSHARE.get((st,n),0.0)
            # the crops are scanned coarsely (a pixel is about 27 units at their sizes): their averages keep the
            # pixels' steps, smoothed out here, in proportion to their share
            if share>0: ink=cv2.GaussianBlur(ink,(0,0),CROP_BLUR*share)
            # (and raised by as much as it is spared, as each style's baseline was set on the unthinned averages)
            extra=0.0
            if n in STEMMED and (st,n) in REFSTEM:
                # one-stem letters average lighter than the rest (their many samples blur sideways): their stems
                # brought to the weight of the style's n h m u
                # (compared as they come out of the thinning: the n h m u may be from the lighter crops, thinned less)
                s=stemw(ink,top,XH_UNITS.get(st,458))-2*(d-CROP_SPREAD*share)
                ref=REFSTEM[(st,n)]-2*d
                if np.isfinite(s) and s<0.95*ref: extra=(ref-s)/2
            ink=thin(ink,d-CROP_SPREAD*share-extra); top+=dy+CROP_SPREAD*share
        segs=trace.trace(ink)
        G[n]=[[(s[0],)+tuple((p[0]+x0,p[1]+top) for p in s[1:]) for s in c] for c in segs]
        adv[n]=int(round(w*1000/36)); src[n]=(where,cnt)
    align(st,G,src)
    # the parentheses: from 0.11 cap height below the baseline to 0.14 above the capitals, as the Fifth Edition's
    # index prints them (and the MUNIX manuals, within its spread); the thinning had taken their tips
    base_=gext(G['n'])[0]; cap_=float(np.median([gext(G[c])[1] for c in 'EFHILTZ' if c in G]))-base_
    for n in ('parenleft','parenright'):
        if G.get(n):
            lo,hi=gext(G[n]); k=(1.25*cap_)/(hi-lo)
            G[n]=scale_glyph(G[n],k,lo,1.0); G[n]=shift(G[n],base_-0.11*cap_-gext(G[n])[0])
    # a j whose side bearing rests on few letter pairs (the bold's) was centred, which its tail pushes right: its
    # stem where the i's is, by the same right side bearing (the two share the stem)
    if G.get('j') and G.get('i') and F_.get('npairs',{}).get((st,'j'),0)<20 and src.get('j',('wp',))[0]!='wp':
        xr=lambda n: max(p[0] for c in G[n] for s in c for p in s[1:])
        dx=(xr('i')-adv['i'])-(xr('j')-adv['j'])
        G['j']=[[(s[0],)+tuple((p[0]+dx,p[1]) for p in s[1:]) for s in c] for c in G['j']]
    for n in VCENTRED:  # signs of no fixed height: centred where the roman's are (its from the most samples)
        if G.get(n):
            lo,hi=gext(G[n])
            if st=='R': VC[n]=(lo+hi)/2
            elif n in VC: G[n]=shift(G[n],VC[n]-(lo+hi)/2)
    for n in CENTRED:   # symmetric signs, centred in troff's widths (the roman $ and hyphen sat to the left)
        if G.get(n):
            xs=[p[0] for c in G[n] for s in c for p in s[1:]]; dx=(adv[n]-(min(xs)+max(xs)))/2 if n in adv else 0
            G[n]=[[(s[0],)+tuple((p[0]+dx,p[1]) for p in s[1:]) for s in c] for c in G[n]]
    special(G,adv,src,d)
    adv['space']=int(round(W['space']*1000/36)); G['space']=[]
    return G,adv,src
def sitting(G):
    """the median bottom of the flat-bottomed lower case h i k l m n r"""
    return float(np.median([gext(G[c])[0] for c in 'hiklmnr' if G.get(c)]))
def font(st, otf=True, built=None):
    G,adv,src=built
    # The C/A/T's Times is large on its body: scaled to the cap height of Metal Time (and of digital Times), so the
    # two set at the same point size match.  Outlines and advances together: the spacing stays troff's.
    G={n:[[(s[0],)+tuple((p[0]*SCALE,(p[1]-BASE[0])*SCALE) for p in s[1:]) for s in c] for c in v] for n,v in G.items()}
    adv={n:int(round(a*SCALE)) for n,a in adv.items()}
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
ITALIC_ANGLE=13.0   # the slant of the italic's stems (the l's, in the font); words' best shear, 0.20, underestimates it
FIGNAMES={'zero','one','two','three','four','five','six','seven','eight','nine'}
MIN_N_OTHER=50   # punctuation and the rest: few samples from running text don't line up; the book's print is sharper
CROP_SPREAD=14.0
SCALE=667/775*656/645   # to standard Times' cap height (Times New Roman's flat capitals, E F H I L T Z, 655 units; Metal Time's 657)
BASE=[0.0]             # where the roman's flat-bottomed lower case sits, as traced: moved onto the baseline
CROP_BLUR=10.0
CROPSHARE={}
MIN_N=8   # below this, the roman and italic take the book's glyph; the bold, with no other source, any real sample
def book_scale(st):
    """font units per px of the book's screenshots: its x-height (x v w z) made the roman's traced x-height (520 units,
    before the fonts' scaling), times the style's ratio to the roman (as resize() gives the averages)"""
    def h(n):
        i=WP[st][n]['ink']; r=np.nonzero((i>0.5).any(1))[0]; return r[-1]-r[0]+1
    return 520*XH_RATIO.get(st,1.0)/float(np.median([h(c) for c in 'xvwz' if c in WP[st]]))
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
    todo=[a for a in sys.argv[1:] if a in 'RIB'] or ['R','I','B']
    if 'R' not in todo:     # the alignment measures the roman: build its outlines first, without writing it
        for s_ in 'RIB': REF[s_]=ref_bottom(s_)
        BASE[0]=sitting(outlines('R',spread('R')[0])[0])
    for st in todo:
        for s_ in 'RIB': REF[s_]=ref_bottom(s_)
        d,r=spread(SPREAD_FROM.get(st,st))
        print(STYLE[st],'MUNIX stems heavier by',' '.join('%.3f'%x for x in r),'of the x-height -> thinned %.1f units'%d)
        b=outlines(st,d)
        if st=='R': BASE[0]=sitting(b[0])
        missing=[n for n in table(st) if n not in b[0] and (n in UNI or '_' in n)]
        print(STYLE[st],'missing:',missing)
        font(st,True,b); font(st,False,b)
