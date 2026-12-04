"""troff's C/A/T width tables (Seventh Edition, usr/src/cmd/troff/font/ft[RIB].c): name -> width in 1/36 em (device
units of 1/432 inch at 6 pt).  Downloaded from the Unix history repository into build/troff/."""
import re, os, subprocess, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import TROFF as D
SRC='https://raw.githubusercontent.com/dspinellis/unix-history-repo/Research-V7/usr/src/cmd/troff/font/ft{}.c'
NAME={'space':'space','!':'exclam','"':'quotedbl','#':'numbersign','$':'dollar','%':'percent','&':'ampersand',
 "' close":'quoteright','(':'parenleft',')':'parenright','*':'asterisk','+':'plus',',':'comma','- hyphen':'hyphen',
 '.':'period','/':'slash',':':'colon',';':'semicolon','<':'less','=':'equal','>':'greater','?':'question','@':'at',
 '[':'bracketleft','\\':'backslash',']':'bracketright','^':'asciicircum','_':'underscore','` open':'quoteleft',
 '{':'braceleft','|':'bar','}':'braceright','~':'asciitilde','bullet':'bullet','square':'square','3/4 em':'emdash',
 'rule':'rule','1/4':'onequarter','1/2':'onehalf','3/4':'threequarters','minus':'minus','fi':'f_i','fl':'f_l',
 'ff':'f_f','ffi':'f_f_i','ffl':'f_f_l','degree':'degree','dagger':'dagger','section':'section','foot mark':'minute',
 'registered':'registered','copywrite':'copyright','cent':'cent'}
FIG=['zero','one','two','three','four','five','six','seven','eight','nine']
def table(f):
    out={}
    p=os.path.join(D,f'ft{f}.c')
    if not os.path.exists(p): subprocess.run(['curl','-sSLf','-o',p,SRC.format(f)],check=True)
    for m in re.finditer(r'(\d+)(?:\+0(\d+))?,\s*/\*(.*?)\*/', open(p).read()):
        w=int(m.group(1)); c=m.group(3).strip()
        if w==0: continue
        if len(c)==1 and c.isalpha(): n=c
        elif len(c)==1 and c.isdigit(): n=FIG[int(c)]
        else: n=NAME.get(c)
        if n and n not in out: out[n]=w
    return out
if __name__=='__main__':
    for f in 'RIB':
        t=table(f); print(f,len(t),' '.join(f'{k}:{v}' for k,v in t.items()))
