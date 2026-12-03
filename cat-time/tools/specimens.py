"""The MUNIX manual's own font specimens, cut out by troff's widths: Table I of the Nroff/Troff User's Manual
(vol. 2A, p. 258: each font's alphabets, figures, punctuation and special characters, 12 p) and the font lines of
the troff tutorial (p. 267, at 9.2 p on a photo-reduced page).  The OCR can't read their special characters, so the
lines are cut by the widths troff set them with (as tools/wpbook.py does for the book's Table I).

    specimen_occurrences() -> {(style, glyph): [(occurrence, point size, baseline)]}  in the form average.py uses"""
import os, sys, pickle, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, IA
from wpbook import line_glyphs, LC, UC, PUNCT, SPEC, FIG
from harvest import fetch, normalize
VOL='Programmers_Manual_Volume_2A'
DIGITS=['one','two','three','four','five','six','seven','eight','nine','zero']
D0=['zero']+DIGITS[:-1]
# (the dash after + is troff's minus, as long as the plus: the hyphen comes from the text)
P258=['exclam','dollar','percent','ampersand','parenleft','parenright','quoteleft','quoteright','asterisk','plus','minus',
      'period','comma','slash','colon','semicolon','equal','question','bracketleft','bracketright','bar']
# (page, line, style, names, space between non-alphanumerics in 1/36 em)
LINES=[(258,9,'R',list(LC),0),(258,10,'R',list(UC),0),(258,11,'R',DIGITS,0),(258,12,'R',P258,9),(258,13,'R',SPEC,9),
       (258,15,'I',list(LC),0),(258,16,'I',list(UC),0),(258,17,'I',DIGITS,0),(258,18,'I',P258,9),(258,19,'I',SPEC,9),
       (258,21,'B',list(LC),0),(258,22,'B',list(UC),0),(258,23,'B',DIGITS,0),(258,24,'B',P258,9),(258,25,'B',SPEC,9),
       (267,23,'R',list(LC)+['space']+D0,0),(267,24,'R',list(UC),0),(267,25,'I',list(LC)+['space']+D0,0),
       (267,26,'I',list(UC),0),(267,27,'B',list(LC)+['space']+D0,0),(267,28,'B',list(UC),0)]
SIZE={258:12.0,267:9.2}
def specimen_occurrences():
    cache=os.path.join(BUILD,'specimens.pkl')
    if os.path.exists(cache): return pickle.load(open(cache,'rb'))
    pages=pickle.load(open(os.path.join(IA,VOL+'.lines.pkl'),'rb'))
    F=pickle.load(open(os.path.join(BUILD,'fit.pkl'),'rb'))
    out={}; img={}
    for pg,li,st,names,gap in LINES:
        if pg not in img: img[pg]=normalize(fetch(VOL,pg))
        g=img[pg]; L=pages[pg][li]
        pts=SIZE[pg]    # the pages' known sizes (the line fit gives 12.4-12.7 for some of Table I's lines)
        # only the line's own extent (a punched hole in the margin is ink too)
        a0=max(L['l']-25,0); a1=min(L['r']+25,g.shape[1])
        o,_=line_glyphs(g[:,a0:a1],(L['t'],L['b']),names,0.2 if st=='I' else 0,st,gap,by_groups='strict' if names is P258 else 'prefer' if names is SPEC else False)
        for c in o.values(): c['x0']+=a0
        sit=[n for n in o if n in set('acemnorsuvwxzABDEHIKLMNRTUXZ')|{'one','two','four','seven','exclam','percent','question','f_i','f_l'}]
        base=float(np.median([o[n]['top']+np.nonzero((o[n]['ink']>0.5).any(1))[0][-1]+1 for n in sit])) if sit else float(L['baseline'])
        for n,c in o.items():
            if n=='space' or n.endswith('.alt'): continue
            ink=c['ink']; cols=np.nonzero((ink>0.5).any(0))[0]
            occ=dict(ink=(np.clip(ink,0,1)*255).round().astype(np.uint8),x0=c['x0'],y0=c['top'],X0=c['x0']+cols[0],
                     name=n,conf=100,specimen=(pg,li))
            out.setdefault((st,n),[]).append((occ,pts,base))
        print(f'p. {pg} line {li} ({st}, {pts:.1f} p): {len(o)} of {len(names)} cut out')
    pickle.dump(out,open(cache,'wb'))
    return out
if __name__=='__main__':
    specimen_occurrences()
