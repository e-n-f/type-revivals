FIG=['zero','one','two','three','four','five','six','seven','eight','nine']
PUNCT={'!':'exclam','$':'dollar','%':'percent','&':'ampersand','’':'quoteright',"'":'quoteright','(':'parenleft',')':'parenright',
 '*':'asterisk','+':'plus',',':'comma','-':'hyphen','.':'period','/':'slash',':':'colon',';':'semicolon','=':'equal','?':'question',
 '[':'bracketleft',']':'bracketright','‘':'quoteleft','`':'quoteleft','|':'bar','†':'dagger','°':'degree','¢':'cent','®':'registered',
 '©':'copyright','—':'emdash','•':'bullet','¼':'onequarter','½':'onehalf','¾':'threequarters','−':'minus','■':'square','□':'square'}
def gname(n):
    if len(n)==1:
        if n.isascii() and n.isalpha(): return n
        if n.isdigit() and n.isascii(): return FIG[int(n)]
        return PUNCT.get(n)
    return n   # ligatures f_i ...
