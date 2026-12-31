"""The faces of Stephenson Blake's 1959 specimen book and where each is shown.

Each face: its page's scan, and its lines of type in order down the page, each (size in points, its text).  A
ligature is written as one character (ﬀ ﬁ ﬂ ﬃ ﬄ, and CT for the c-t ligature, which has no Unicode character of its
own); a space is a space in the line, between whose neighbours no spacing is measured; a line's text None, a line
not read.  A size's label
("72 Point"), the running head and the folio are passed over by their height.
"""

CT = '\ue000'          # the c-t ligature (a private-use character; its glyph is named c_t)
# Caslon Old Face's sorts with no Unicode character of their own, each a private-use character: Q with its tail
# under U or u; the long s's ligatures (but ſt, which has its own, U+FB05); its uniform (lining) figures
QU, Qu = '\ue001', '\ue002'
LONG = {'ſb': '\ue003', 'ſh': '\ue004', 'ſi': '\ue005', 'ſk': '\ue006', 'ſl': '\ue007', 'ſſi': '\ue008', 'ſſl': '\ue009',
        'ſt': 'ﬅ'}
LINING = {d: chr(0xE010 + int(d)) for d in '0123456789'}
FF_OLD = '\ue00b'     # Caslon Old Face Italic's old-fashioned ff, beside its long s's ligatures
# a swash capital (Thorowgood Italic's ball-terminal A M N V W Y): a private-use character, U+E100 plus the letter's
# code; its glyph is named A.swsh and so on
SW = {c: chr(0xE100 + ord(c)) for c in 'ABCDEGJKMNPRSTVWY' + 'hkvw'}
# (Old Style No. 5 Italic's are A D E M N P R S T; Caslon Old Face Italic's are A B C D E G J K M N P R T V Y, and its alternate lower case h k v w; its ſh with the
# looped h, too, as ſh's swash, U+E00A)
SW['ſh'] = '\ue00a'
SW['¶'] = '\ue00c'      # (Cheltenham's pilcrow with a curled tail)
# (Union Pearl's second F, G and T, and its second b, d, h, l and long s)
SW.update({c: chr(0xE100 + ord(c)) for c in 'Fbdlſ'})

FACES = {
    'BaskervilleOldFace': dict(
        page=19, scan='1959StephensonBlake_0022.jp2',
        lines=[(72, 'ABCabc'), (60, 'DEFdefg'), (48, 'GHIJhijklm'), (36, 'KLMNnopqrstu'),
               (30, 'OPQRSTUVWXY'), (30, 'vwxyzæœ ﬀﬂﬃﬄ' + CT),
               (24, 'ABCDEFGHIJKLMNO'), (24, 'PQRSTUVWXYZÆŒ&'), (24, 'abcdefghijklmnopqrstuvwxy'),
               (24, 'zæœﬁﬀﬂﬃﬄ' + CT), (24, '1234567890£$ ,.:;-!?’(')]),
    'ThorowgoodRoman': dict(
        page=86, scan='1959StephensonBlake_0091.jp2',
        lines=[(60, 'AB abc'), (48, 'CDEdefgh'), (36, 'FGHIJKLM'), (36, 'ijklmnopqrs'), (30, 'NOPQRSTUVW'),
               (30, 'tuvwxyzﬁﬀﬂﬃﬄ'), (18, 'XYZŒÆ&1234567890£'), (18, 'abcdefghijklmnopqrstu'),
               (12, 'ABCDEFGHIJKLMNOPQRSTU'), (12, 'VWXYZÆŒ&'), (12, 'abcdefghijklmnopqrstuvwxyzæœ'),
               (12, 'ﬁﬀﬂﬃﬄ 1234567890£$ ,.:;-!?’([')]),
    'ThorowgoodItalic': dict(
        page=87, scan='1959StephensonBlake_0092.jp2',
        ink=0.7,              # grey levels taken for ink: the hairlines print grey, and break at 0.5
        kerned=True,          # its sorts overhang: touching ones cut along seams, and descenders' balls placed
        slant=16.5,           # degrees, measured on the 12 point lines (the 36 point ones lean 19-20)
        lines=[(60, 'ABabc'), (48, 'CDEdefg'), (36, 'FGHIJKL'), (36, 'hijklmnopq'), (30, 'MNOPQRSTU'),
               (30, 'rstuvwxyzæœ&'), (18, 'WXYZ& ' + ''.join(SW[c] for c in 'AMNVWY')),
               (18, None),           # abcdefghijklmnopqrst: its hairlines print broken, d k n p r in pieces
               (12, SW['A'] + 'ABCDEFGHIJKL' + SW['M'] + 'M' + SW['N'] + 'NOPQ'),
               (12, 'RSTU' + SW['V'] + 'V' + SW['W'] + 'WX' + SW['Y'] + 'YZÆŒ&'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ'), (12, 'ﬁﬀﬂﬃﬄ 1234567890£$ ,.:;-!?’(')]),
    'ModernNo20': dict(
        page=12, scan='1959StephensonBlake_0015.jp2',
        ink=0.7,              # its hairlines print grey, and break at 0.5 (a p's bowl from its stem)
        lines=[(48, 'ABCDEFG'), (48, 'abcdefghijk'), (36, 'HIJKLMNOPQ'), (36, 'lmnopqrstuvwxy'),
               (30, 'RSTUVWXYZÆŒ'), (30, 'zæœﬁﬀﬂﬃﬄ123456£'), (24, 'ABCDEFGHIJKLMNOPQ?'),
               (24, 'abcdefghijklmnopqrstuvwxyz'), (18, 'ABCDEFGHIJKLMNOPQRS9'),
               (18, 'æœﬁﬀﬂﬃﬄ& 1234567890£$ ,.:;-!?’'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXZ'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ &')]),
    'ModernNo20Italic': dict(
        page=14, scan='1959StephensonBlake_0017.jp2',
        ink=0.7, kerned=True, slant=16.0,   # degrees: 15.5-17 on its 30 to 14 point lines
        lines=[(30, 'ABCDEFGHIJKL'), (30, 'abcdefghijklmnopqrs'), (24, 'MNOPQRSTUVWXYZÆ'),
               (24, 'tuvwxyzæœﬁﬀﬂﬃﬄ1234567'), (18, 'ABCDEFGHIJKLMNOPQRS'), (18, 'abcdefghijklmnopqrstuvwxyzæœ&'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVW'), (14, 'XYZÆŒ& 1234567890£$ ,.:;-!?’('),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, None), (12, None), (12, None), (12, None),   # 12 point: not needed
               # 10 point (its capitals' line, too short for a line of type, isn't found): its $, whose stroke runs
               # the full height as the roman's does; 14 point's shows only a stub above and below
               (10, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 1234567890£$')],
        more=True),           # 10 point's running text, and 8 to 5 point, below, not read
    'Bodoni': dict(
        page=20, scan='1959StephensonBlake_0023.jp2',
        ink=0.6,
        lines=[(48, 'ABCDEFGHIJ'), (48, 'abcdefghijklm'), (36, 'KLMNOPQRSTUV'), (36, 'nopqrstuvwxyzæœ!'),
               (30, 'WXYZÆŒABCDEFG'), (30, 'abcdefghijklmnopqrstu'), (24, 'HIJKLMNOPQRSTUVWXY'),
               (24, 'vwxyzæœ1234567890£$ .:;!?'), (18, 'ABCDEFGHIJKLMNOPQRSTUVW'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂ'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, '1234567890£$ ,.:;-!?’([ *†‡§‖¶℔℞@')],
        more=True),           # the page number, below
    'BodoniItalic': dict(
        page=21, scan='1959StephensonBlake_0024.jp2',
        ink=0.6, kerned=True,
        slant=12.0,           # degrees, 12-12.5 on every line
        lines=[(24, 'ABCDEFGHIJKLMNOPQ'), (24, 'abcdefghijklmnopqrstuvwx'), (18, 'RSTUVWXYZÆŒ ABCDEFGHIJK'),
               (18, 'yzæœﬁﬀﬂﬃﬄ 1234567890£$ ,.:;!?)'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 12356'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'), (12, '1234567890£$ ,.:;-!?“(')],
        more=True),           # 10 to 6 point, and the roman's 10 to 6 point, below
    # the roman's 10 point lines at the foot of the italic's page, upright: its running text sets the letters in
    # words, which the alphabets' lines don't (e between h and m, o before f); for spacing only
    'BodoniText': dict(
        page=21, scan='1959StephensonBlake_0024.jp2',
        ink=0.6,
        lines=[(10, None)] * 13 + [
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (10, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 1234567890£$'),
               (10, '“Each of them the said James Blake and John Stephenson shall'),
               (10, 'employ himself regularly and assiduously in the management')],
        more=True),           # 8 and 6 point, below
    'CaslonOldFace': dict(
        page=30, scan='1959StephensonBlake_0033.jp2',
        ink=0.6,
        oldstyle=True,        # its figures old style: 3 4 5 7 9 hang below the line
        lines=[(14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (14, QU + '& 1234567890£$ ,.:;-!?(['),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ' + CT + Qu),
               (14, ' '.join(['ſ'] + [LONG[x] for x in ('ſb', 'ſh', 'ſt', 'ſi', 'ſk', 'ſl', 'ſſi', 'ſſl')]
                             + [LINING[d] for d in '1234567890']))],
        more=True),           # its SMALL CAPS line, 12 to 6 point, below
    'ModernNo17': dict(
        page=10, scan='1959StephensonBlake_0013.jp2',
        ink=0.6,
        lines=[(12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, '1234567890£$ ,.:;-!?’)')],
        more=True),           # its running text (with small capitals and italic), and 10 to 5 point, below
    'ModernNo17Italic': dict(
        page=11, scan='1959StephensonBlake_0014.jp2',
        ink=0.7, kerned=True, slant=16.0,     # degrees: 15.5-16.5 on its lines of text
        lines=[(12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ&'),
               (12, '1234567890£$ ,.:;-!?’'),
               (12, 'Few records are left to-day of the other two partners'),
               (12, 'of Blake, Garnett & Co. John Stephenson (1790-'),
               (12, '1864) was a young man well known in the small'),
               (12, 'Sheﬃeld society of his day for his exceptional skill'),
               (12, 'and enterprise, but as a workman neither he nor his')],
        more=True),           # 10 to 5 point, below
    'OldStyleNo5': dict(
        page=17, scan='1959StephensonBlake_0020.jp2',
        ink=0.6,
        lines=[(30, 'ABCDEFGHIJKL'), (30, 'abcdefghijklmnopq'), (24, 'MNOPQRSTUVWXY'), (24, 'rstuvwxyzæœ1234567'),
               (18, 'ABCDEFGHIJKLMNOPQR!'), (18, 'abcdefghijklmnopqrstuvwxyz'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUV'), (14, 'WXYZÆŒ& 1234567890£$'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœ ,.:;-!?’(')],
        more=True),           # 12 to 6 point, below (and 72 to 36 point on page 16)
    'OldStyleNo5Italic': dict(
        page=18, scan='1959StephensonBlake_0021.jp2',
        ink=0.6, kerned=True, slant=17.0,     # degrees: 16.5-17.5 on its lines
        touching=(5, 6),      # its 18 and 14 point capitals' Q and J touch the lower case below
        lines=[(36, 'ABCDEabcdef'), (30, 'FGHIJKLMNOP'), (30, 'ghijklmnopqrstuvw'), (24, 'QRSTUVWXYZÆŒ'),
               (24, 'xyzæœ1234567890£'), (18, 'ABCDEFGHIJKLMNOPQ'), (18, 'abcdefghijklmnopqrstuvwxyz'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUV'), (14, 'abcdefghijklmnopqrstuvwxyzæœ 1234'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (12, 'ÆŒ& 1234567890£$'), (12, 'abcdefghijklmnopqrstuvwxyzæœ ,.:;-!?’'),
               (12, 'Special characters: ' + ' '.join(SW[c] for c in 'ADEMNPRST'))],
        more=True),           # 10 to 6 point, below
    'CheltenhamItalic': dict(
        page=41, scan='1959StephensonBlake_0044.jp2',
        ink=0.6, kerned=True, slant=13.0,
        lines=[(36, 'ABCDEFabcdefgh'), (30, 'GHIJKLMNOPQRS'), (30, 'ijklmnopqrstuvwxyzæœ'),
               (24, 'TUVWXYZÆŒ' + Qu + '& !?('), (24, 'ﬁﬀﬂﬃﬄ' + CT + ' 1234567890£$'),
               (18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ' + CT + '&'),
               # its 12 point shows swash capitals and alternate h v w, each after its plain letter
               (12, ''.join(c + SW[c] if c in 'ABDEGMNPR' else c for c in 'ABCDEFGHIJKLMNOPQR')),
               (12, ''.join(c + SW[c] if c in 'TV' else c for c in 'STUVWXYZÆŒ') + Qu + '& 1234567890£$'),
               (12, ''.join(c + SW[c] if c in 'hvw' else c for c in 'abcdefghijklmnopqrstuvwxyzæœ') + 'ﬁﬀﬂﬃﬄ ,.:;-!?’(')],
        more=True),           # 10 to 6 point, below
    'OldStyleNo2': dict(
        page=6, scan='1959StephensonBlake_0009.jp2',
        ink=0.6,
        touching=(6,),        # its 14 point capitals' Q reaches the figures below
        lines=[(30, 'ABCDEFGHIJKLM'), (30, 'abcdefghijklmnopqrstu'), (24, 'NOPQRSTUVWXYZÆŒ'),
               (24, 'vwxyzæœﬁﬀﬂﬃﬄ1234567£'), (18, 'ABCDEFGHIJKLMNOPQRSTU'), (18, 'abcdefghijklmnopqrstuvwxyz æœﬁﬂ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXY'), (14, 'ZÆŒ&1234567890£$ ,.:;-!?’(['),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆ'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ123456')],
        more=True),           # 12 point text, and 10 to 6 point, below
    'OldStyleNo2Italic': dict(
        page=7, scan='1959StephensonBlake_0010.jp2',
        ink=0.7, kerned=True, oldstyle=True, slant=17.0,     # degrees: 16.5-18 on its lines; ink 0.7 holds its hairlines
        touching=(6,), drop_cut=True,      # its 14 point capitals' Q reaches the line below, its tail's foot over the $
        lines=[(30, 'ABCDEFGHIJKLM'), (30, 'abcdefghijklmnopqrstuv'), (24, 'NOPQRSTUVWXYZÆ'),
               (24, 'wxyzæœﬁﬀﬂﬃﬄ& 1234678£'),       # (its 24 point shows no 5)
               (18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (14, 'YZÆŒ& 1234567890£$ ,.:;-!?’('),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆ&'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 12345678')],
        more=True),           # 12 point text, and 10 to 6 point, below
    'WestminsterOldStyle': dict(
        page=35, scan='1959StephensonBlake_0038.jp2',
        ink=0.6,
        lines=[(24, 'ABCDEFGHIJKLMNOP'), (24, 'abcdefghijklmnopqrstuvwx'),
               (18, 'QRSTUVWXYZÆŒ' + QU + Qu + '&'), (18, 'abcdefghijklmnopqrstuvwxyzæœ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (14, 'YZÆŒ' + QU + Qu + '& 1234567890£$ ,.:;-!?’([¶'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœ' + CT),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (12, 'abcdefghijklmnopqrstuvwxyzæœ& 1234567890£$')],
        more=True),           # 12 point text, and 10 to 6 point, below
    'Verona': dict(
        page=48, scan='1959StephensonBlake_0051.jp2',
        ink=0.6,
        lines=[(36, 'ABCDEabcdefgh'), (30, 'FGHIJKLMNOPQ'), (30, 'ijklmnopqrstuvwxyz'),
               (24, 'RSTUVWXYZÆŒ&£'), (24, 'abcdefghijklmnopqrstuvw'),
               (18, 'ABCDEFGHIJKLMNOPQRSTU'), (18, 'abcdefghijklmnopqrstuvwxyzæœ' + CT),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXY'), (14, 'abcdefghijklmnopqrstuvwxyzæœ' + CT + 'ﬆ& ,.:;-!?'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (12, 'abcdefghijklmnopqrstuvwxyzæœ' + CT + 'ﬆ&'),
               (12, '1234567890£$ ,.:;-?!’)]')],
        more=True),           # 12 point text, and 10 to 6 point, below
    'CaslonOldFaceHeavy': dict(
        page=32, scan='1959StephensonBlake_0035.jp2',
        ink=0.6,
        lines=[(48, 'ABCDabcd'), (36, 'EFGHIJefghijk'), (30, 'KLMNOPlmnopq'),
               (24, 'QRSTUVWXYZÆŒ!'), (24, 'rstuvwxyzæœ 234567£'),
               (18, 'ABCDEFGHIJKLMNOPQRS'), (18, 'abcdefghijklmnopqrstuvw xyz'),     # (w and x set a space apart)
               (14, 'ABCDEFGHIJKLMNOPQRSTUVW'), (14, 'XYZÆŒ& 1234567890£$ ,.:;-!?’(['),
               (14, None)],      # (its k and l touch, and a speck past the œ makes up the count: passed over)
        more=True),           # 12 and 10 point, and smaller, below
    'ConsortBoldCondensed': dict(
        page=60, scan='1959StephensonBlake_0065.jp2',
        ink=0.6,
        touching=(7,),        # its 14 point figures' line and lower case touch
        lines=[(30, 'ABCDEFGHIJKLMN'), (30, 'abcdefghijklmnopqrstu'), (24, 'OPQRSTUVWXYZÆŒ,.:;-!?’'),
               (24, 'vwxyzæœﬃ&1234567890£$'), (18, 'ABCDEFGHIJKLMNOPQRSTUV'), (18, 'abcdefghijklmnopqrstuvwxyzﬁﬃﬄ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (14, 'ÆŒ& 1234567890£$ ,.:;-!?’(['),
               (14, 'abcdefghijklmnopqrstuvwxyzﬁﬀﬂﬃﬄ'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, '1234567890£$ ,.:;-!?’([')],
        more=True),           # 12 point text, and 10 to 6 point, below
    'ConsortBold': dict(
        page=61, scan='1959StephensonBlake_0066.jp2',
        ink=0.6,
        lines=[(36, 'ABCDEFGHJ'), (36, 'abcdefghijkm'),        # (its 36 point shows no I or l)
               (30, 'KLMNOPQRST'), (30, 'nopqrstuvwxyz'),
               (24, 'UVWXYZÆŒ&,.:;-!?('), (24, 'æœﬁﬀﬂﬃﬄ12345678'),
               (18, 'ABCDEFGHIJKLMNOPQ'), (18, 'RSTUVWXYZÆŒ&12£$'), (18, 'abcdefghijklmnopqrstuv'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (14, 'ÆŒ& 1234567890£$ ,.:;-!?’)]'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃ')],
        more=True),           # 12 point and smaller, below
    'WindsorElongated': dict(
        page=74, scan='1959StephensonBlake_0079.jp2',
        ink=0.6,
        lines=[(36, 'ABCDEFGHIJKLMNOPQ'), (36, 'abcdefghijklmnopqrstuv'),
               (30, 'RSTUVWXYZÆŒ&123456789'), (30, 'abcdefghijklmnopqrstuvwxyz'),
               (24, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (24, 'abcdefghijklmnopqrstuvwxyzæœ1234£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ ,.:;-!?'), (18, 'abcdefghijklmnopqrstuvwxyzæœ& 1234567890£$'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (14, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$ ,.:;-!?’ ([')],
        more=True),           # 14 point text, and 12 point and smaller, below
    'BoldLatin': dict(
        page=83, scan='1959StephensonBlake_0088.jp2',
        ink=0.6,
        lines=[(24, 'ABCDEFGHIJKLMN'), (24, 'abcdefghijklmnopqrs'), (24, 'tuvwxyzæœﬁﬀﬂﬃﬄ&'),
               (18, 'ABCDEFGHIJKLMNOPQR'), (18, 'abcdefghijklmnopqrstuvwxy'), (18, '1234567890£$& ,.:;-’!?'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (12, 'ÆŒ& 1234567890£$ ,.:;-!?’'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ ﬁﬀﬂﬃﬄ')],
        more=True),           # 12 point text, and 10 to 6 point, below (its 48 to 30 point are on page 82)
    'KeyboardLight': dict(
        page=88, scan='1959StephensonBlake_0093.jp2',
        ink=0.6,
        lines=[(72, 'ABCDEFabcdefgh'), (60, 'GHIJKLMijklmnopq'), (48, 'NOPQRSTU rstuvwxyz?'),
               (36, 'VWXYZÆŒ1234 abcdefghijklm'), (30, 'ABCDEFGHIJKLMN abcdefghijklmno'),
               (24, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;!?'), (24, 'abcdefghijklmnopqrstuvwxyzæœ 123456789£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’(['), (18, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # 14 point and smaller, below
    'Keyboard': dict(
        page=89, scan='1959StephensonBlake_0094.jp2',
        ink=0.6,
        lines=[(72, 'ABCDEFabcdefg'), (60, 'GHIJKLM hijklmn'), (48, 'NOPQRSTUV opqrstuvw'),
               (36, 'WXYZÆŒ& xyzæœ12345678£'), (30, 'ABCDEFGHIJKLMN abcdefghijklmno'),
               (24, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;!?'), (24, 'abcdefghijklmnopqrstuvwxyzæœ 123456789£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’(['), (18, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # 14 point and smaller, below
    'ElongatedSansSerifs': dict(
        page=150, scan='1959StephensonBlake_0155.jp2',
        ink=0.6,
        lines=[(48, 'ABCDEFGHIJKLM'), (36, 'NOPQRSTUVWXYZÆŒ'), (30, 'ABCDEFGHIJKLMNOPQR'),
               (24, 'STUVWXYZÆŒ& 123456789'), (22, 'ABCDEFGHIJKLMNOPQRSTUVWX'),
               (20, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.'),
               (18, ':;-!?’ 1234567890£$ ABCDEFGHIJKLMN')],
        more=True),           # 12 to 6 point, in two columns, below
    'GranbyLight': dict(
        page=100, scan='1959StephensonBlake_0105.jp2',
        ink=0.6,
        # (its 24 point, Large Face and Small Face on the one body, not read)
        lines=[(48, 'ABCDE abcde'), (42, 'FGHIJK fghijklm'), (36, 'LMNOPQ nopqrst'), (30, 'RSTUVWX uvwxyzæœ'),
               (24, None), (24, None), (24, None),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'), (18, 'abcdefghijklmnopqrstuvwxyz 1234567£')],
        more=True,            # its 14 to 8 point, in two columns, below
        # (the 10 point's $ is printed as an S)
        columns=[dict(x=(300, 2970), top=7000,
                      lines=[(14, 'ABCDEFGHIJKLMNOPQ'), (14, 'RSTUVWXYZ 12345678£'), (14, 'abcdefghijklmnopqrstuvw'),
                             (10, 'ABCDEFGHIJKLMNOPQRSTUV'), (10, 'WXYZÆŒ&1234567890£S ,.:;-!?’'),
                             (10, 'abcdefghijklmnopqrstuvwxyzæœ')]),
                 dict(x=(2970, 5620), top=7000,
                      lines=[(12, 'ABCDEFGHIJKLMNOPQR'), (12, 'STUVWXYZÆŒ& 12345£$'),
                             (12, 'abcdefghijklmnopqrstuvwxy')])]),
    'Planting': dict(
        page=25, scan='1959StephensonBlake_0028.jp2',
        ink=0.6, oldstyle=True,
        lines=[(18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'abcdefghijklmnopqrstuvwxyzæœ'),
               (14, 'UVWXYZÆŒ& ABCDEFGHIJKLMN'), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ ?!'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ&'),
               (12, '1234567890£$ ,.:;-?!’)]')],
        more=True),           # 10 to 6 point, and its italic, below
    'PlantingItalic': dict(
        page=25, scan='1959StephensonBlake_0028.jp2',
        ink=0.6, kerned=True, oldstyle=True, slant=15.5,     # degrees: 15.25-15.5 on its 18 point lines
        lines=[],
        more=True,            # (the roman, above)
        # the italic, below the roman: read as one full-width column from its heading down
        columns=[dict(x=(0, 10000), top=5500,
                      lines=[(18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬂ'),
                             (14, 'UVWXYZÆŒ& ABCDEFGHIJKLMN'), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 123'),
                             (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
                             (12, '1234567890£$ ,.:;-!?’(')])]),
    'Time': dict(
        page=36, scan='1959StephensonBlake_0039.jp2',
        ink=0.6,
        lines=[(48, 'ABCDEFG'), (48, 'abcdefghijkl'), (36, 'HIJKLMNOPQ'), (36, 'mnopqrstuvwxy'),
               (30, 'RSTUVWXYZÆŒ'), (30, 'zæœﬁﬀﬂﬃﬄ2345678'), (24, 'ABCDEFGHIJKLMNO'),
               (24, 'abcdefghijklmnopqrstuv'), (18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'UVWXYZÆŒ&'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœ'), (18, 'ﬁﬀﬂﬃﬄ 1234567890£$ ,.:;-!?([')]),
    'TimeItalic': dict(
        page=38, scan='1959StephensonBlake_0041.jp2',
        ink=0.6, kerned=True, slant=16.0,     # degrees: 15.25-16.25 on its lines
        lines=[(24, 'ABCDEFGHIJKLMNOP'), (24, 'abcdefghijklmnopqrstuvw'), (18, 'QRSTUVWXYZÆŒ&123456789'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœ ﬁﬂ'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆ'),
               (14, 'Œ& 1234567890£$ ,.:;-!?‘’'), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ')],
        more=True),           # 12 point and smaller, below
    'TimeBold': dict(
        page=39, scan='1959StephensonBlake_0042.jp2',
        ink=0.6,
        lines=[(36, 'ABCDEFGHJK'), (36, 'abcdefghijklmno'), (30, 'LMNOPQRSTUV?'), (30, 'pqrstuvwxyz&ﬁﬂﬄ£!'),
               (24, 'WXYZÆŒ£$123456789'), (24, 'abcdefghijklmnopqrstuvw'), (18, 'ABCDEFGHIJKLMNOPQRST'),
               (18, 'abcdefghijklmnopqrstuvwxyzﬁﬀﬂ'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXY'),
               (14, 'ZÆŒ& 1234567890£$ ,.:;-!?‘’(['), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ')],
        more=True),           # 12 point and smaller, below
    'WinchesterMedium': dict(
        page=42, scan='1959StephensonBlake_0045.jp2',
        ink=0.6,
        lines=[(24, 'ABCDEFGHIJKLMNOPQR'), (24, 'abcdefghijklmnopqrstuvwxy'), (18, 'STUVWXZÆŒ& 124567890£$'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœ :!?'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆ'),
               (14, 'Œ& 1234567890£$ ,.:;!?’(['), (14, 'abcdefghijklmnopqrrstuvwxyzæœ'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # 12 point text, and 10 point, below
    'WinchesterMediumItalic': dict(
        page=43, scan='1959StephensonBlake_0046.jp2',
        ink=0.6, kerned=True, slant=9.0,      # degrees: 8.75-9.0 on its lines
        lines=[(24, 'ABCDEFGHIJ abcdefghijk'), (18, 'KLMNOPQRSTUVWXYZÆŒ'), (18, 'lmnopqrstuvwxyzæœ1234567890'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (14, 'ÆŒ& 1234567890£$ ,.:;-!?’('),
               (14, 'abcdefghijklmnopqrstuvwxyzæœ')],
        more=True),           # 12 and 8 point, in two columns, and another face, below
    'CheltenhamBold': dict(
        page=45, scan='1959StephensonBlake_0048.jp2',
        ink=0.6,
        lines=[(30, 'LMNOPQRSTUVW'), (30, 'pqrstuvwxyzæœ1234'), (24, 'ABCDEFGHIJKLMNOP'),
               (24, 'abcdefghijklmnopqrstuvw'), (18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'abcdefghijklmnopqrstuvwxyz23'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (14, 'YZÆŒ& 1234567890£$ ,.:;-!?’(['),
               (14, 'abcdefghijklmnopqrrstuvwxyzæœ'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'),
               (12, 'abcdefghijklmnopqrstuvwxyz 1234567890£$')],
        more=True),           # 12 point text, and 10 point, below (its 72 to 36 point are on page 44)
    'CheltenhamBoldItalic': dict(
        page=46, scan='1959StephensonBlake_0049.jp2',
        ink=0.6, kerned=True, slant=15.75,    # degrees: 15.5-16.0 on its lines
        lines=[(30, 'ABCDEFGHIJKM'), (30, 'abcdefghijklmnopqr'), (24, 'NOPQRSTUVWXYZ'),
               (24, 'stuvwxyzæœ1234567£'), (18, 'ABCDEFGHIJKLMNOPRSTU'), (18, 'abcdefghijklmnopqrstuvwxyz&'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (14, 'YZÆŒ& 1234567890£$ ,.:;-!?’('),
               (14, 'abcdefghijklmnopqrstuvwxyzæœ'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'),
               (12, 'abcdefghijklmnopqrstuvwxyz 1234567890£$')],
        more=True),           # 12 point text, and 10 point, below
    'Vibia': dict(
        page=22, scan='1959StephensonBlake_0025.jp2',
        ink=0.6,
        lines=[(48, 'ABCDEabcdef'), (42, 'FGHIJKLghijklm'), (36, 'MNOPQRnopqrstu'), (30, 'STUVWXYZÆŒ&123'),
               (30, 'vwxyzæœﬁﬀﬂﬃﬄ,.:;!?’('), (24, 'ABCDEFGHIJKLMNOPQRS'), (24, 'abcdefghijklmnopqrstuvwxyz')],
        more=True,            # the columns, and 12 to 6 point, below
        columns=[dict(x=(0, 3050), top=5850, lines=[(18, 'ABCDEFGHIJKLM'), (18, 'abcdefghijklmnopqr')]),
                 dict(x=(3050, 6070), top=5850, lines=[(14, 'NOPQRSTUVWXYZ&'), (14, '1234567890£$ ,.:;-!?“'),
                                                       (14, 'stuvwxyzæœﬁﬀﬂﬃﬄ')])]),
    'VeronaBoldCondensed': dict(
        page=52, scan='1959StephensonBlake_0055.jp2',
        ink=0.6,
        lines=[(48, 'ABCDabcdefg'), (42, 'EFGHIJhijklmn'), (36, 'KLMNO opqrstuv'), (30, 'PQRSTUVwxyzæœ 12'),
               (24, 'WXYZÆŒ&abcdefghijkm'), (18, 'ABCDEFGHIJKLMNOPQRSTUVW'), (18, 'abcdefghijklmnopqrstuvwxyzæœ&!?'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆ&'), (14, 'abcdefghijklmnopqrstuvwxyzæœ 123456789£'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&,.:;-!?’(['), (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        touching=(9,), part=True,   # its 12 point capitals' ( and [ reach down beside the lower case below
        more=True),           # 12 point text, and 10 point in two columns, below
    'VibiaItalic': dict(
        page=23, scan='1959StephensonBlake_0026.jp2',
        ink=0.6, kerned=True, slant=11.25,    # degrees: 11.0-11.25 on its lines
        lines=[(36, 'ABCDEFG abcdefghij'), (30, 'HIJKLMNOPQRSTUVW'), (30, 'klmnopqrstuvwxyzæœﬁﬀﬃ'),
               (24, 'XYZÆŒ' + Qu + 'ABCDEFGHIJKLMN'), (24, 'ﬂﬄgy& 1234567890£$ ,.:;-!?’('),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄgy23'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ' + Qu + '&'), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄgy'),
               (14, '1234567890£$ ,.:;-!?’(')],
        more=True),           # 12 to 6 point below
    'ClearBold': dict(
        page=54, scan='1959StephensonBlake_0057.jp2',
        ink=0.6,
        lines=[(48, 'ABCD abcdef'), (42, 'EFGHIJghijklm'), (36, 'KLMNOnopqrstu'), (30, 'PQRSTUVvwxyz 123'),
               (24, 'WXYZ&456abcdefghijkln'), (18, 'ABCDEFGHIJKLMNOPQRSTU'), (18, 'abcdefghijklmnopqrstuvwxyz7890'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (14, 'abcdefghijklmnopqrstuvwxyz&'),
               (14, '1234567890£$ ,.:;-!?’([')],
        more=True),           # 12 and 8 point, in two columns, below
    'ClearBoldItalic': dict(
        page=55, scan='1959StephensonBlake_0058.jp2',
        ink=0.6, kerned=True, slant=15.25,    # degrees: 14.75-15.5 on its lines
        lines=[(48, 'ABCDabcde'), (42, 'EFGH fghijkl'), (36, 'IJKLM mnopqrs'), (30, 'NOPQRStuvwxyz&'),
               (24, 'TUVWXYZabcdefghijk'), (18, 'ABCDEFGHIJKLMNOPRST'), (18, 'abcdefghijklmnopqrstuvwxyz&'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUV'), (14, 'WXYZ& 1234567890£$ ,.:;-!?’('),
               (14, 'abcdefghijklmnopqrstuvwxyz')],
        more=True),           # 12 and 8 point, in two columns, below
    'ClearExtraBold': dict(
        page=56, scan='1959StephensonBlake_0059.jp2',
        ink=0.6,
        lines=[(48, 'ABCD abcd'), (42, 'EFGHI efghij'), (36, 'JKLMN klmnop'), (30, 'OPQRST qrstuvwx'),
               (24, 'UVWXYZ& yz 12345£'), (18, 'ABCDEFGHIJKLMNOPQRS'), (18, 'abcdefghijklmnopqrstuvwxy'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVW'), (14, 'XYZ& 1234567890£$ ,.:;-!?’(['),
               (14, 'abcdefghijklmnopqrstuvwxyz')],
        more=True),           # 12 and 8 point, in two columns, below
    'VeronaExtraBold': dict(
        page=53, scan='1959StephensonBlake_0056.jp2',
        ink=0.6,
        lines=[(48, 'ABCDabcd'), (42, 'EFGH efghij'), (36, 'IJKLMklmnop'), (30, 'NOPQRS qrstuvw'),
               (24, 'TUVWXYZ xyzæœ12'), (18, 'ABCDEFGHIJKLMNOPQRS'), (18, 'abcdefghijklmnopqrstuvwxyz2'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUW'), (14, 'abcdefghijklmnopqrstuvwxyzæœ123'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (12, 'ÆŒ& 1234567890£$ ,.:;-!?’(['),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ')],
        more=True),           # 10 and 8 point, in two columns, below
    'VeronaItalic': dict(
        page=49, scan='1959StephensonBlake_0052.jp2',
        ink=0.6, kerned=True, slant=12.5,     # degrees: 10.5 (capitals) to 14.0 (lower case) on its lines
        lines=[(36, 'ABCDE abcdefg'), (30, 'FGHIJKLMNOP'), (30, 'hijklmnopqrstuvwxy'), (24, 'QRSTUVWXYZÆŒ'),
               (24, 'zæœﬁﬀﬂﬃﬄﬆ' + CT + ' 1234567£'), (18, 'ABCDEFGHIJKLMNOPQR'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœﬁ'), (14, 'ABCDEFGHIJKLMNOPQRSTUVW'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ' + CT + 'ﬆ'),
               (12, 'ABCDEFGHIJKLMN' + SW['N'] + 'OPQRST' + SW['T'] + 'UVWXY'), (12, 'ZÆŒ& 1234567890£$ ,.:;-?!’('),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ' + CT + 'ﬆ')],
        more=True),           # 10 and 8 point below
    'VeronaBold': dict(
        page=50, scan='1959StephensonBlake_0053.jp2',
        ink=0.6,
        lines=[(48, 'ABCDabcde'), (42, 'EFGHfghijkl'), (36, 'IJKLM mnopqr'), (30, 'NOPQRSTUVWX'),
               (30, 'stuvwxyzæœ&,.:;!?’'), (24, 'YZÆŒ&1234567890£'), (24, 'abcdefghijklmnopqrstu'),
               (18, 'ABCDEFGHIJKLMNOPQRS'), (18, 'abcdefghijklmnopqrstuvwxyz&'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWZ'), (14, 'abcdefghijklmnopqrstuvwxyzæœ 1234£'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆ'), (12, 'Œ& 1234567890£$ ,.:;-!?’(['),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ')],
        touching=(12,), part=True,  # its 12 point ( and [ reach down beside the lower case below
        more=True),           # 10 and 8 point below
    'VeronaBoldItalic': dict(
        page=51, scan='1959StephensonBlake_0054.jp2',
        ink=0.6, kerned=True, slant=8.5,      # degrees: 8.0-9.0 on its lines
        lines=[(24, 'ABCDEFGHIJKLMN'), (24, 'abcdefghijklmnopqrstuv'), (18, 'OPQRSTUVWXYZÆŒ&,.:;-'),
               (18, 'wxyzæœﬁﬀﬂﬃﬄ1234567890£$'), (14, 'ABCDEFGHIJKLMNOPQRSTUVW'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆ'),
               (12, 'Œ& 1234567890£$ ,.:;-!?’('), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ' + CT + 'ﬆ')],
        touching=(2,), part=True,   # its 18 point capitals' Q and punctuation reach into the lower case below
        more=True),           # 12 to 8 point, and Verona Bold Extended, below
    'VibiaTitling': dict(
        page=24, scan='1959StephensonBlake_0027.jp2',
        ink=0.6, erase=[(1515, 8355, 1545, 8385)],  # (a speck between its 18 point 3 and 4)
        lines=[(48, 'ABCDEF'), (48, 'GHIJKLM'), (42, 'NOPQRST'), (42, 'UVWXYZ'), (36, 'ABCDEFGHIJ'),
               (36, 'KLMNOPQRS'), (30, 'TUVWXYZÆŒ'), (24, 'ABCDEFGHIJKLMNO'), (18, 'ABCDEFGHIJKLMNOPQRS'),
               (18, 'TUVWXYZÆŒ& ,.:;-!?’'), (18, '1234567890£$')]),
    'GranbyLightItalic': dict(
        page=101, scan='1959StephensonBlake_0106.jp2',
        ink=0.6, slant=8.25,  # degrees: 8.0-8.5 on its lines
        # (its punctuation only at 8 point: a colon twice and no full stop, its double quotes printed as two singles)
        # (its 24 point, Large Face and Small Face on the one body, not read)
        lines=[(48, 'ABCDE abcde'), (42, 'FGHIJK fghiklm'), (36, 'LMNOPQ nopqrst'), (30, 'RSTUVW uvwxyzæœ'),
               (24, None), (24, None), (24, None),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (18, 'abcdefghijklmnopqrstuvwxyz 1234567£')],
        more=True,            # its 14 to 8 point, in two columns, below
        columns=[dict(x=(300, 3150), top=7000,
                      lines=[(14, 'ABCDEFGHIJKLMNOPQ'), (14, 'RSTUVWXYZ& 123456£'), (14, 'abcdefghijklmnopqrstuvw'),
                             (10, 'ABCDEFGHIJKLMNOPQRSTU'), (10, 'VWXYZÆŒ& 1234567890£$'),
                             (10, 'abcdefghijklmnopqrstuvwxyzæœ')]),
                 dict(x=(3150, 5800), top=7000,
                      lines=[(12, 'ABCDEFGHIJKLMNOPQ'), (12, 'RSTUVWXYZ& 123456£'),
                             (12, 'abcdefghijklmnopqrstuvwxy'), (8, 'ABCDEFGHIJKLMNOPQRSTUVW'),
                             (8, 'XYZÆŒ& 1234567890£$ ,::;-!? ’ ‘ ‘ ’ ’ (')])]),
    'GranbyLightCondensed': dict(
        page=99, scan='1959StephensonBlake_0104.jp2',
        ink=0.6,
        # (its 24 point Small Face, the smaller face on the same body, not read)
        lines=[(48, 'ABCDEF abcdefghi'), (36, 'GHIJKLMNO jklmnopqrs'), (30, 'PQRSTUVWXYZÆŒ& :;!? $'),
               (30, 'tuvwxyzæœ 1234567890£'), (24, 'ABCDEFGHIJKLMNOPQRSTUVWXY'),
               (24, 'abcdefghijklmnopqrstuvwxyzæœ :!?'), (24, None), (24, None),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’'), (18, 'abcdefghijklmnopqrstuvwxyzæœ1234567890£$ ([')],
        more=True,            # its 14 to 8 point, in two columns, below
        columns=[dict(x=(300, 3250), top=7100,
                      lines=[(14, 'ABCDEFGHIJKLMNOPQRSTUVW'), (14, 'XYZÆŒ&1234567890£$,.:;-!?'),
                             (14, 'abcdefghijklmnopqrstuvwxyzæœ’')]),
                 dict(x=(3250, 5800), top=7100,
                      lines=[(12, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (12, 'YZÆŒ& 1234567890£$ ,.:;-!?’'),
                             (12, 'abcdefghijklmnopqrstuvwxyzæœ')])]),
    'GranbyItalic': dict(
        page=104, scan='1959StephensonBlake_0109.jp2',
        ink=0.6, slant=8.5,   # degrees: 8.25-8.75 on its lines
        # (its 24 point, Large Face and Small Face on the one body, not read)
        lines=[(48, 'ABCD abcde'), (42, 'EFGHIJ fghijkl'), (36, 'KLMNOP mnopqr'), (30, 'QRSTUVW stuvwxy'),
               (24, None), (24, None), (24, None)],
        more=True,            # its 18 to 6 point, in two columns, below
        # (its 12 point capitals want J; its 8 point's double quotes are printed as pairs of singles)
        columns=[dict(x=(300, 3030), top=6150,
                      lines=[(18, 'ABCDEFGHIJKLM'), (18, 'abcdefghijklmnopr'), (12, 'ABCDEFGHIKLMNOPQRST'),
                             (12, 'UVWXYZ& 1234567890£'), (12, 'abcdefghijklmnopqrstuvwxy'),
                             (8, 'ABCDEFGHIJKLMNOPQRSTUVWXY'), (8, 'ZÆŒ& 1234567890£$ ,.:;-!? ’ ‘ ‘ ’ ’ ('),
                             (8, 'abcdefghijklmnopqrstuvwxyzæœ')]),
                 dict(x=(3030, 5800), top=6150,
                      lines=[(14, 'ABCDEFGHIJKLMNO'), (14, 'PQRSTUVWXYZ&123'), (14, 'abcdefghijklmnopqrst'),
                             (10, 'ABCDEFGHIJKLMNOPQRS'), (10, 'TUVWXYZ& 1234567890£$'),
                             (10, 'abcdefghijklmnopqrstuvwxy')])]),
    'Granby': dict(
        page=103, scan='1959StephensonBlake_0108.jp2',
        ink=0.6,
        # (its 72 to 36 point on page 102, not read; its 24 point Small Face, the smaller face on the same body, not
        # read; its double quotes are pairs of closing singles, the opening ones too)
        lines=[(30, 'ABCDEFGHIJKLM'), (30, 'abcdefghijklmnop'), (24, 'NOPQRSTUVWXYZ&'), (24, 'qrstuvwxyz12345678£'),
               (24, None), (24, None), (18, 'ABCDEFGHIJKLMNOPQRSTUVWY'), (18, 'abcdefghijklmnopqrstuvwxyz 23456'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ& ,.:;-!?’('), (14, 'abcdefghijklmnopqrstuvwxyzæœ1234567890£'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&,.:;-!? ’ ’ ’ ’ ’ ('),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$ abcd')],
        more=True),           # its 10 to 5 point, in two columns, below
    'GranbyCondensed': dict(
        page=105, scan='1959StephensonBlake_0110.jp2',
        ink=0.6,
        # (its 24 point Small Face, the smaller face on the same body, not read)
        lines=[(48, 'ABCDE abcdefg'), (42, 'FGHIJKL hjklmno'), (36, 'MNOPQRS pqrstuvw'), (30, 'TUVWXYZ xyzæœ1234'),
               (24, 'ABCDEFGHIJKL abcdefghijklm'), (24, None), (24, None),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& !?'), (18, 'abcdefghijklmnopqrstuvwxyzæœ 12345678')],
        more=True,            # its 14 to 8 point, in two columns, below
        # (its 14 point capitals want X, its 10 point's G, its 12 point's M; its double quotes are printed as pairs
        # of singles)
        columns=[dict(x=(300, 3180), top=6950,
                      lines=[(14, 'ABCDEFGHIJKLMNOPQRSTU'), (14, 'VWYZÆŒ& 1234567890£$'),
                             (14, 'abcdefghijklmnopqrstuvwxyz'), (10, 'ABCDEFHIJKLMNOPQRSTUVWXYZÆ'),
                             (10, 'Œ& 1234567890£$ ,.:;-!? ’ ‘ ‘ ’ ’ ( ['), (10, 'abcdefghijklmnopqrstuvwxyzæœ')]),
                 dict(x=(3180, 5800), top=6950,
                      lines=[(12, 'ABCDEFGHIJKLNOPQRSTUVW'), (12, 'XYZÆŒ& 1234567890£$')])]),
    'GranbyBold': dict(
        page=107, scan='1959StephensonBlake_0112.jp2',
        ink=0.6,
        # (its 72 to 36 point on page 106, not read; its 24 point Small Face, the smaller face on the same body, not
        # read)
        lines=[(30, 'ABCDEFGHIJKLM'), (30, 'abcdefghijklmnop'), (24, 'NOPQRSTUVWXYZÆ&'), (24, 'qrstuvwxyz 12345678£'),
               (24, None), (24, None), (18, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (18, 'abcdefghijklmnopqrstuvwxyz23456'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;!'), (14, 'abcdefghijklmnopqrstuvwxyzæœ 123456789£'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’(['),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$ abc')],
        touching=(10,), part=True,  # its 12 point capitals' [ reaches into the lower case below
        more=True),           # its 10 to 5 point, in two columns, below
    'GranbyBoldCondensed': dict(
        page=109, scan='1959StephensonBlake_0114.jp2',
        ink=0.6,
        # (its 72 to 36 point on page 108, not read; its 24 point Small Face, the smaller face on the same body, not
        # read)
        lines=[(30, 'ABCDEFGHIJKLMNO'), (30, 'abcdefghijklmnopqr'), (24, 'PQRSTUVWXYZÆŒ&,.:;-!?’'),
               (24, 'stuvwxyzæœ 1234567890£'), (24, None), (24, None), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'),
               (18, 'abcdefghijklmnopqrstuvwxyz 123456£'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ( ['),
               (14, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;!?’ ( ['),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # its 12 point text, and 10 to 6 point in two columns, below
    'GranbyExtraBold': dict(
        page=111, scan='1959StephensonBlake_0116.jp2',
        ink=0.6,
        # (its 72 to 42 point on page 110, not read; its 24 point Small Face, the smaller face on the same body, and its
        # 12 point text, not read; its 10 point's double quotes are printed as pairs of singles)
        lines=[(30, 'ABCDEFGHIJKLM'), (30, 'abcdefghijklmno'), (24, 'NOPQRSTUVWXYZÆ&'), (24, 'pqrstuvwxyz1234567£'),
               (24, None), (24, None), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXZ'), (18, 'abcdefghijklmnopqrstuvwxyz 980£'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&,.:;!?'), (14, 'abcdefghijklmnopqrstuvwxyzæœ 123456789£'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;!?’ ( ['), (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$'),
               (12, None), (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!? ’ ‘ ‘ ’ ’ ( ['),
               (10, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # its 10 point text, below
    'GranbyElephant': dict(
        page=113, scan='1959StephensonBlake_0118.jp2',
        ink=0.6,
        # (its 72 to 48 point on page 112, not read; its 24 point Small Face, the smaller face on the same body, not
        # read)
        lines=[(36, 'ABCDEFGHI'), (36, 'abcdefghijkl'), (30, 'JKLMNOPQRS'), (30, 'mnopqrstuvwx'),
               (24, 'TUVWXYZÆŒ& ,.:;'), (24, 'yz&123456789£$'), (24, None), (24, None),
               (18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'abcdefghijklmnopqrstuvwxy'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXY'),
               (14, 'abcdefghijklmnopqrstuvwxyz123456£'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'),
               (12, '1234567890£$ ,.:;-!?’ ( ['), (12, 'abcdefghijklmnopqrstuvwxyzæœ')],
        more=True),           # its 12 point text, below
    'GranbyShadow': dict(
        page=114, scan='1959StephensonBlake_0119.jp2',
        ink=0.6,
        # (capitals, figures and punctuation only; each letter prints as its face and its shadow, apart)
        lines=[(72, 'ABCD'), (60, 'EFGHIJK'), (48, 'LMNOPQ'), (36, 'RSTUVWXYZÆ'), (30, 'ABCDEFGHIJKL'),
               (24, 'ABCDEFGHIJKLMN'), (24, 'OPQRSTUVWXYZ'), (24, 'ÆŒ& ,.:;-!?’()'), (24, '1234567890£$')],
        pieces=True),
    'GranbyInlined': dict(
        page=115, scan='1959StephensonBlake_0120.jp2',
        ink=0.6,
        # (its 72 and 60 point on page 114's facing page, not shown; its points and stops are cut through by the inline,
        # printing as two halves; its 36 point lower case not read, its inlined r and s too close to part)
        lines=[(48, 'ABCDEFGH'), (48, 'abcdefghij'), (36, 'IJKLMNOPQRS'), (36, None),
               (30, 'TUVWXYZÆŒ& !?'), (30, 'xyzæœ12345678£'), (24, 'ABCDEFGHIJKLMNOPQRST'),
               (24, 'UVWXYZÆŒ& 1234567890'), (24, 'abcdefghijklmnopqrstuvwx'), (18, 'ABCDEFGHIJKLMNOPQRSTUVWX'),
               (18, 'YZÆŒ& 1234567890£$ ,.:;-!?’'), (18, 'abcdefghijklmnopqrstuvwxyzæœ')],
        pieces=True),
    'CondensedSansSerifsNo5': dict(
        page=117, scan='1959StephensonBlake_0122.jp2',
        ink=0.6,
        # (its 72 to 48 point on page 116, not read; its 12 point text not read; its 18 point's Q reaches into the line
        # below)
        lines=[(36, 'ABCDEFGHIJKLM'), (36, 'abcdefghijklmnopqr'), (24, 'NOPQRSTUVWXYZÆŒ ,.:;-!?'),
               (24, 'stuvwxyzæœﬁﬀﬂﬃﬄ1234567'), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXY'),
               (18, 'ZÆŒ& 1234567890£$ ,.:;-!?’ ( ['), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬃﬄ'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ ,.:;-!?’ ( [ $'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 123456789£'), (12, None), (12, None),
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ( [')],
        touching=(4,), part=True,
        more=True),           # its 10 point lower case and text, and 8 and 6 point in two columns, below
    'GrotesqueNo6': dict(
        page=118, scan='1959StephensonBlake_0123.jp2',
        ink=0.6,
        # (its 12 and 10 point text not read)
        lines=[(36, 'ABCDEFGHIJKL'), (36, 'abcdefghijklmn'), (30, 'MNOPQRSTUVWX'), (30, 'opqrstuvwxyzæœﬁ'),
               (24, 'XYZÆŒ&1234567890£'), (24, 'abcdefghijklmnopqrstuv'), (18, 'ABCDEFGHIJKLMNOPQRSTU'),
               (18, 'abcdefghijklmnopqrstuvwxyz'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 4'), (12, None),
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ [ ('),
               (10, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 567890£$')],
        more=True),           # its 10 point text, and 8 and 6 point in two columns, below
    'GrotesqueNo10': dict(
        page=119, scan='1959StephensonBlake_0124.jp2',
        ink=0.6,
        # (its 12 and 10 point text not read; its 18 point capitals want R)
        lines=[(42, 'ABCD abcdef'), (30, 'EFGHIJghijklmn'), (24, 'KLMNOPQRSTUVW'), (24, 'opqrstuvwxyz12345£'),
               (18, 'ABCDEFGHIJKLMNOPQSTU'), (18, 'abcdefghijklmnopqrstuvwxyzœ'), (14, 'ABCDEFGHIJKLMNOPQRSTUVW'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœ ,.:;?!’ ( ['), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ1234567£$'), (12, None),
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ( ['),
               (10, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # its 10 point text, and 8 and 6 point in two columns, below
    'CondensedSansSerifsNo10': dict(
        page=120, scan='1959StephensonBlake_0125.jp2',
        ink=0.6,
        lines=[(42, 'ABCDEFGHIJKLMN'), (42, 'abcdefghijklmnopqrs'), (30, 'OPQRSTUVWXYZÆŒ&123'),
               (30, 'tuvwxyzæœ&£1234567890'), (24, 'ABCDEFGHIJKLMNOPQRSTUVW'),
               (24, 'abcdefghijklmnopqrstuvwxyzæœ,.:;!'), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&£$12'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂ3456890'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ£1234567890'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀ&.,:;-’!?abcdefghijklmn'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ£$1234567890ABCDEFGHIJ'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ&,.:;-?!abcdefghijklmnopqrstuvwxyzæ')],
        more=True),           # its 10 and 8 point in two columns, below
    'CondensedSansSerifsItalic': dict(
        page=121, scan='1959StephensonBlake_0126.jp2',
        ink=0.6, slant=14.0,  # degrees: 14-14.25 on its capitals' lines
        # (its 12 and 10 point text not read)
        lines=[(36, 'ABCDEFGHIJKLM'), (36, 'abcdefghijklmnop'), (24, 'NOPQRSTUVWXYZÆŒ&£$'),
               (24, 'qrstuvwxyzæœﬁﬀﬂﬃﬄ12345'), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
               (18, 'ÆŒ& 1234567890£$ ,.:;-!?’ ('), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& 1234567£'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (12, None), (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& 1234567890£$'),
               (10, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ ,.:;-!?’ (')],
        erase=[(5250, 4810, 5275, 4835)],   # (a speck below its 18 point ﬄ)
        more=True),           # its 10 point text, and 8 and 6 point in two columns, below
    'CondensedSansSerifsNo7': dict(
        page=123, scan='1959StephensonBlake_0128.jp2',
        ink=0.6,
        # (its 94 to 36 point on page 122, not read; its text not read; its 14 and 12 point's [ and Q reach into the
        # lower case below, and their two lines are parted)
        lines=[(30, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (30, 'abcdefghijklmnopqrstuvwxyzæœﬁﬃ'),
               (24, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (24, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& !,.:;-?’'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ123456'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ÆŒ&.,:;-!?’ ( ['), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 1234567890£$'),
               (14, None), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ( ['),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 1234567890£$')],
        touching=(6, 8), part=True,
        more=True),           # its 12 point text, and 10 to 6 point, below
    'CondensedSansSerifsNo12': dict(
        page=125, scan='1959StephensonBlake_0130.jp2',
        ink=0.6,
        # (its 60 to 36 point on page 124, not read; its 30 point Small Face, the smaller face on the same body, and its
        # text and 12 point and smaller, not read; its 14 point capitals' [ and Q reach into the lower case below, and
        # the two lines are parted)
        lines=[(30, 'ABCDEFGHIJKLMNOPQRSTUVWXY'), (30, 'abcdefghijklmnopqrstuvwxyzæ'), (30, None), (30, None),
               (24, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (24, 'abcdefghijklmnopqrstuvwxyzæœ1234£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ123456'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ( ['),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ1234567890£$')],
        touching=(8,), part=True,
        more=True),           # its 14 point text, and 12 to 6 point in two columns, below
    'NarrowSansItalic': dict(
        page=127, scan='1959StephensonBlake_0132.jp2',
        ink=0.6, slant=8.0,   # degrees: 8-8.25 on its capitals' lines
        # (its 72 to 36 point on page 126, not read; its text not read; its 30 point capitals want W)
        lines=[(30, 'ABCDEFGHIJKLMNOPQRSTUVXY'), (30, 'abcdefghijklmnopqrstuvwxyz 23'),
               (24, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ,.:;!?'), (24, 'abcdefghijklmnopqrstuvwxyz12345678'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&,.:;!?’ ( £'), (18, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ('), (14, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$'),
               (14, None), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ('),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # its 12 point text, and 10 to 6 point, below
    'GrotesqueNo18': dict(
        page=129, scan='1959StephensonBlake_0134.jp2',
        ink=0.6,
        # (its 60 to 36 point on page 128, not read; its text not read; its 10 point capitals' Q reaches into the lower
        # case below, and the two lines are parted)
        lines=[(30, 'ABCDEFGHIJKLMNO'), (30, 'abcdefghijklmnopq'), (24, 'ABCDEFGHIJKLMNOPQRS'),
               (24, 'abcdefghijklmnopqrstuvw'), (18, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (18, 'abcdefghijklmnopqrstuvwxyzæœ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (14, 'abcdefghijklmnopqrstuvwxyzæœ 12345'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’'), (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£'),
               (12, None), (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ 1234567890£$'),
               (10, 'abcdefghijklmnopqrstuvwxyzæœ& ,.:;-!?’ ( [')],
        touching=(11,), part=True,
        more=True),           # its 10 point text, and 8 and 6 point in two columns, below
    'CondensedSansSerifsNo6': dict(
        page=131, scan='1959StephensonBlake_0136.jp2',
        ink=0.6,
        # (its 72 to 36 point on page 130, not read; its text, and 10 point and smaller, not read; its 24 point capitals
        # shown from V only)
        lines=[(30, 'ABCDEFGHIJKLMNOPQRSTU'), (30, 'abcdefghijklmnopqrstuvwx'),
               (24, 'VWXYZÆŒ 1234567890£$ ,.:;-!?’'), (24, 'abcdefghijklmnopqrstuvwxyzæœ&'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ ,.:;-’!?'), (18, 'abcdefghijklmnopqrstuvwxyzæœ&12345678'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&1234567890£$'), (14, 'abcdefghijklmnopqrstuvwxyzæœ ,.:;-!?’ ( ['),
               (14, None), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ& 1234567890£$ ,.:;-!?’'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ')],
        more=True),           # its 12 point text, and 10 to 6 point, below
    'GrotesqueNo9': dict(
        page=133, scan='1959StephensonBlake_0138.jp2',
        ink=0.6,
        # (its 72 to 36 point on page 132, not read; its text, and 8 and 6 point, not read; its 24 point shown from R and
        # t only, following on from its 30 point)
        lines=[(30, 'ABCDEFGHIJKLMNOPQ'), (30, 'abcdefghijklmnopqrs'),
               (24, 'RSTUVWXYZÆŒ& ,.:;-!?’ ( [ $'), (24, 'tuvwxyzæœ 1234567890£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (18, 'abcdefghijklmnopqrstuvwxyz 12£'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (14, 'abcdefghijklmnopqrstuvwxyzæœ'),
               (14, '1234567890£$ ,.:;-!?’ ( ['),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ( ['),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$'), (12, None), (12, None),
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ( ['),
               (10, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        more=True),           # its 10 point text, and 8 and 6 point in two columns, below
    'GrotesqueNo9Italic': dict(
        page=135, scan='1959StephensonBlake_0140.jp2',
        ink=0.6, slant=12.0,  # degrees, on its 30 point capitals
        # (its 72 to 36 point on page 134, not read; its text, and 8 and 6 point, not read; its 24 point shown from Q and
        # t only, following on from its 30 point; its 18 point lower case wants q)
        lines=[(30, 'ABCDEFGHIJKLMNOP'), (30, 'abcdefghijklmnopqrs'),
               (24, 'QRSTUVWXYZÆŒ&,.:;-!?’$'), (24, 'tuvwxyzæœ 1234567890£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXY'), (18, 'abcdefghijklmnoprstuvwxyzæœ,.:;!'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (14, 'abcdefghijklmnopqrstuvwxyzæœ'),
               (14, '1234567890£$ ,.:;-!?’ ('),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ('),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$'), (12, None), (12, None),
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ& ,.:;-!?’ ('),
               (10, 'abcdefghijklmnopqrstuvwxyzæœ 1234567890£$')],
        touching=(13,), part=True,
        more=True),           # its 10 point text, and 8 and 6 point, below
    'GrotesqueNo8': dict(
        page=137, scan='1959StephensonBlake_0142.jp2',
        ink=0.6,
        # (its 72 to 36 point on page 136, not read; its text, and 8 and 6 point, not read; its 24 point shown from M and
        # p only, following on from its 30 point)
        lines=[(30, 'ABCDEFGHIJKL'), (30, 'abcdefghijklmno'), (24, 'MNOPQRSTUVWXY'), (24, 'pqrstuvwxyz123456'),
               (18, 'ABCDEFGHIJKLMNOPQR'), (18, 'abcdefghijklmnopqrstuw'),
               (14, 'ABCDEFGHIJKLMNOPQRSTU'), (14, 'abcdefghijklmnopqrstuvwxyz'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXY'), (12, 'ZÆŒ& 1234567890£$ ,.:;-!?’ ( ['),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀ'),
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (10, '1234567890£$ ,.:;-!?’ ( ['),
               (10, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ')],
        pieces=True,          # (a 12 point capital printed in two pieces)
        more=True),           # its 10 point text, and 8 and 6 point in two columns, below
    'WideSans': dict(
        page=139, scan='1959StephensonBlake_0144.jp2',
        ink=0.6,
        # (its 48 to 24 point on page 138, not read; its text, and 8 and 6 point, not read; its 18 point wants I and j)
        lines=[(18, 'ABCDEFGHJKLM'), (18, 'NOPQRSTUVWX'), (18, 'abcdefghiklmno'),
               (14, 'ABCDEFGHIJKLMNO'), (14, 'PQRSTUVWXYZÆŒ'), (14, '1234567890£$ ,.:;!?'),
               (14, 'pqrstuvwxyzæœ& -‘’('),
               (12, 'ABCDEFGHIJKLMNOPQRS'), (12, 'TUVWXYZÆŒ& ,.:;-!?‘’('), (12, 'abcdefghijklmnopqrstuv'),
               (12, 'wxyzæœ 1234567890£$'),
               (10, 'ABCDEFGHIJKLMNOPQRSTU'), (10, 'VWXYZÆŒ&1234567890£$'), (10, 'abcdefghijklmnopqrstuvwxy')],
        more=True),           # its 10 point text, and 8 and 6 point, below
    'DoricNo1Italic': dict(
        page=140, scan='1959StephensonBlake_0145.jp2',
        ink=0.6, slant=16.0,  # degrees, on its 24 point capitals
        # (its text, and 10 and 8 point, not read)
        lines=[(24, 'ABCDEFGHIJKLMNO'), (24, 'PQRSTUVWXYZÆŒ'), (24, 'abcdefghijklmnopqr'), (24, 'stuvwxyz123456789'),
               (18, 'ABCDEFGHIJKLMNOPQR'), (18, 'STUVWXYZÆŒ&,.:;’-?)'), (18, 'abcdefghijklmnopqrstuv'),
               (18, 'wxyzæœ£$1234567890'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (12, 'YZÆŒ&£$1234567890,.:;’-!?('),
               (12, 'abcdefghijklmnopqrstuvwxyzæœ')],
        more=True),           # 10 point and its text, and 8 point, below
    'CondensedSansSerifsNo1': dict(
        page=141, scan='1959StephensonBlake_0146.jp2',
        ink=0.6,
        # (capitals only; its 12 and 10 point, side by side, and 8 and 6 point, not read)
        lines=[(36, 'ABCDEFGHIJKL'), (36, 'MNOPQRSTUV&'), (30, 'ABCDEFGHIJKLMNOPQ'), (30, 'RSTUVWXYZ&1234567'),
               (24, 'ABCDEFGHIJKLMNOPQRSTU'), (24, 'VWXYZÆŒ& 1234567890£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (18, 'ÆŒ& 1234567890£$ ,.:;-!?’ ( [ ABCD')],
        more=True),           # 12 to 6 point, in two columns, below
    'CondensedSansSerifsNo8': dict(
        page=142, scan='1959StephensonBlake_0147.jp2',
        ink=0.6,
        # (capitals only: its 60, 48 and 42 point, one alphabet between them, not read; 14 point and smaller not read.
        # Its 24 and 18 point are capitals and small capitals, each shown as a line of capitals and a line of small
        # capitals, 0.87 of their height: the small capitals read as the capitals of a size of their own, 21 and 16)
        lines=[(60, None), (48, None), (42, None), (36, 'ABCDEFGHJKLM'), (30, 'NOPQRSTUVWXYZ&'),
               (24, 'ABCDEFGHIJKLMNOPQRS'), (21, 'TUVWXYZÆŒ& 12345678£'),
               (18, 'ABCDEFGHIJKLMNOPQRSTUVW'), (16, 'XYZÆŒ& 1234567890£$ ,.:;-!?’ ( AB')],
        more=True),           # its 14 point, capitals and small capitals, below; 12 and 8 point on page 143
    'GrotesqueNo7': dict(
        page=143, scan='1959StephensonBlake_0148.jp2',
        ink=0.6,
        # (capitals only; capitals and small capitals, the small capitals 0.82 to 0.86 of the capitals' height, read as
        # the capitals of a size of their own: 24 point's 20, 18's 15 and 12's 11.  Its 10 point's small capitals, and 6
        # and 5 point, not read)
        lines=[(24, 'ABCDEFGHIJKL'), (24, 'MNOPQRSTUV'), (20, 'WXYZ&12345678'),
               (18, 'ABCDEFGHIJKLMNO'), (18, 'PQRSTUVWXYZÆŒ'), (15, 'ABCDEFGHIJKLMNOPQR'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUV'), (12, 'WXYZÆŒ& 1234567890£$ ,.:;!'), (11, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
               (10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ& ,.:;-!?’')],
        more=True),           # the rest of 10 point, 6 and 5, and Condensed Sans Serifs No. 8's 12 and 8, below
    'CondensedSansSerifsNo4': dict(
        page=145, scan='1959StephensonBlake_0150.jp2',
        ink=0.6,
        # (capitals only; its 60 to 42 point on page 144, and 12 point and smaller, not read)
        lines=[(36, 'ABCDEFGHIJKLMN'), (36, 'OPQRSTUVWXYZ&'), (30, 'ABCDEFGHIJKLMNOPRS'),
               (30, 'TUVWXYZÆŒ& ,.:;-!?’ £$'), (24, 'ABCDEFGHIJKLMNOPQRSTUVWX'),
               (24, 'YZÆŒ& 1234567890£$ ,.:;-!?’('), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'),
               (18, '1234567890£$ ,.:;-!?’ ABCDEFGHIJKLMN')],
        more=True),           # 12 to 6 point below
    'GrotesqueNo4': dict(
        page=146, scan='1959StephensonBlake_0151.jp2',
        ink=0.6,
        # (capitals only; its 36 and 30 point one alphabet between them; 10 point and smaller not read.  Its 12 point's
        # co sort is left out)
        lines=[(36, 'ABCDEFGH'), (30, 'IJKLMNOPQRS'), (30, 'TUVWXYZ&123'),
               (24, 'ABCDEFGHIJKLMN'), (24, 'OPQRSTUVWXYZ&'),
               (18, 'ABCDEFGHIJKLMNOPQ'), (18, 'RSTUVWXYZÆŒ& 234£'),
               (14, 'ABCDEFGHIJKLMNOPQRSTU'), (14, 'VWXYZÆŒ&1234567890£$ !?'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXY'), (12, 'ZÆŒ & 1234567890£$ ,.:;-!?’( ABC')],
        erase=[(1420, 6800, 1700, 7010)],   # (its 12 point's co sort)
        more=True),           # 10 to 6 point below
    'GrotesqueNo3': dict(
        page=147, scan='1959StephensonBlake_0152.jp2',
        ink=0.6,
        # (capitals only; its 48, 36 and 30 point one alphabet between them, as its 24 and 18 point are; 10 point and
        # smaller not read.  Its 12 point's co sort is left out)
        lines=[(48, 'ABCDEF'), (36, 'GHIJKLMNO'), (30, 'PQRSTUVWXY'), (24, 'ABCDEFGHIJKLMN'),
               (18, 'OPQRSTUVWXYZÆŒ&'), (14, 'ABCDEFGHIJKLMNOPQRST'), (14, 'UVWXYZÆŒ& 1234567890£'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (12, 'ÆŒ & 1234567890£$ ,.:;-!?’( ABCDE')],
        erase=[(1320, 6720, 1590, 6940)],   # (its 12 point's co sort)
        more=True),           # 10 to 6 point below
    'CondensedSansSerifsNo37': dict(
        page=149, scan='1959StephensonBlake_0154.jp2',
        ink=0.6,
        # (capitals only; its 72 to 42 point on page 148, and 14 point and smaller, not read; its 30 point figures want 9)
        lines=[(36, 'ABCDEFGHIJKLMNOPQR'), (36, 'STUVWXYZÆŒ& 12345'), (30, 'ABCDEFGHIJKLMNOPQRSTUV'),
               (30, 'WXYZÆŒ& 123456780£$ ,.:;'), (24, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
               (24, 'ÆŒ& 1234567890£$ ,.:;-!?’ ( ['), (18, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'),
               (18, '1234567890£$ ,.:;-!?’( ABCDEFGHIJKLM')],
        more=True),           # 14 to 8 point, in two columns, below
    'Echo': dict(
        page=151, scan='1959StephensonBlake_0156.jp2',
        ink=0.6,
        # (capitals, figures and punctuation only, its 84 to 60 point one alphabet between them; an outline letter with
        # its shadow)
        lines=[(84, 'ABCDE'), (72, 'FGHIJKL'), (60, 'MNOPQRS'), (60, 'TUVWXYZ'), (48, 'ABCDEFGŒÆ'),
               (48, '&£$,.:;!?-‘’('), (48, '1234567890')]),
    'Chisel': dict(
        page=153, scan='1959StephensonBlake_0158.jp2',
        ink=0.6,
        # (its 72 and 60 point, on page 152, not read; a shaded letter, inlined)
        lines=[(48, 'MNOPQRST'), (48, 'wxyzæœ ,.:;!?'), (48, '34567890£$'), (36, 'UVWXYZÆŒ&'),
               (36, 'abcdefghijklmn'), (36, 'opqrstuvwxyzæ'), (30, 'ABCDEFGHIJKMNOP'),
               (30, 'QRSTUVWXYZÆŒ&'), (30, 'abcdefghijklmnopqrs'), (30, 'tuvwxyzæœ'),
               (30, '1234567890£$ ,.:;-!?’')]),
    'ChiselLarge': dict(
        page=152, scan='1959StephensonBlake_0157.jp2',
        ink=0.6,
        # (Chisel's 72 and 60 point, read for its L alone)
        lines=[(72, None), (72, None), (72, None), (60, 'FGHIJKL')],
        more=True),           # its 60 point lower case and figures, below
    'ChiselExpandedLarge': dict(
        page=154, scan='1959StephensonBlake_0159.jp2',
        ink=0.6,
        # (Chisel Expanded's 48 and 42 point, its 42 point read to link the sizes of page 155, which share no characters)
        lines=[(48, None), (48, None), (48, None), (48, None), (42, 'GHIJ'), (42, 'KLMN'), (42, 'klmno'),
               (42, 'pqrstu'), (42, '2345£')]),
    'ChiselExpanded': dict(
        page=155, scan='1959StephensonBlake_0160.jp2',
        ink=0.6,
        lines=[(36, 'OPQRST'), (36, 'UVWXY'), (36, 'vwxyz&'), (36, '1234567'), (30, 'ABCDEF'), (30, 'GHIJKLM'),
               (30, 'abcdefghi'), (30, 'jklmnopq'), (18, 'NOPQRSTU'), (18, 'VWXYZÆ&'), (18, 'Œ ,.:;-!?’ rstuv'),
               (18, 'wxyzæœ 12'), (18, '34567890£$')]),
    'FrysOrnamented': dict(
        page=156, scan='1959StephensonBlake_0161.jp2',
        ink=0.6,
        # (capitals only, its 60 to 30 point one alphabet between them; Sans Serifs Shaded below.  Its 36 and 30 point
        # capitals, 0.97 and 0.80 of the others' height, read as 35 and 24 point)
        lines=[(60, 'ABCD'), (48, 'EFGHIJ'), (35, 'KLMNOPQ'), (24, 'RSTUVWXYZ'),
               (36, None), (30, None), (14, None), (14, None)]),
    'SansSerifsShaded': dict(
        page=156, scan='1959StephensonBlake_0161.jp2',
        ink=0.75,   # (its hairline outlines broken at a darker reading)
        # (capitals, figures and points only; Fry's Ornamented above)
        lines=[(60, None), (48, None), (36, None), (30, None),
               (36, 'ABCDEFGHIJ'), (30, 'KLMNOPQRSTUVW'), (14, 'ABCDEFGHIJKLMNOPQRSTUVWXY'),
               (14, 'ZÆŒ& 1234567890£$ ,.:;-!?’')]),
    'OldFaceOpen': dict(
        page=157, scan='1959StephensonBlake_0162.jp2',
        ink=0.6,
        # (capitals, figures and points only; its 60 to 30 point one alphabet between them, its 42 point capitals, 0.93
        # of the others' height, read as 39 point)
        lines=[(60, 'ABCD'), (48, 'EFGHIJK'), (39, 'LMNOPQ'), (30, 'RSTUVWXYZ'), (24, 'ABCDEFGHIJKL'),
               (18, 'ABCDEFGHIJKLMNOP'), (18, 'QRSTUVWXYZ& 1234£'), (14, 'ABCDEFGHIJKLMNOPQRST'),
               (14, 'UVWXYZÆŒ& 123456789£'), (12, 'ABCDEFGHIJKLMNOPQRSTUVW'),
               (12, 'XYZÆŒ& 1234567890£$ ,.:;-!?’')]),
    'ThorneShaded': dict(
        page=158, scan='1959StephensonBlake_0163.jp2',
        ink=0.6,
        # (capitals, figures and points only; its 48, 36 and 30 point one alphabet between them, its 30 point capitals,
        # 0.91 of the others' height, read as 27 point)
        lines=[(48, 'ABCDE'), (48, 'FGHIJ'), (36, 'KLMNOPQ'), (36, 'RSTUVW'), (27, 'XYZ& 123456'),
               (27, '7890£$ ,.:;-!?’'), (24, 'ABCDEFGHIJK'), (24, 'LMNOPQRSTUV'), (24, 'WXYZ& ,.:;-!?’'),
               (24, '1234567890£$')]),
    'Dominus': dict(
        page=159, scan='1959StephensonBlake_0164.jp2',
        ink=0.6,
        # (its 48, 36 and 30 point one fount between them)
        lines=[(48, 'ABCD abcd'), (36, 'EFGHIJKLMN'), (36, 'efghijklmnopqr'), (30, 'OPQRSTUVWXY'),
               (30, 'stuvwxyz 123456£'), (24, 'ABCDEFGHIJKLMNO'), (24, 'abcdefghijklmnopqrst'),
               (18, 'PQRSTUVWXYZ& ,.:;-!?’ AB'), (18, 'uvwxyz 1234567890£$ abc'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVW'), (14, 'abcdefghijklmnopqrstuvwxyz ,.:;-!?’'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'), (12, 'abcdefghijklmnopqrstuvwxyz'),
               (12, '1234567890£$ ,.:;-!?’')]),
    'Recherche': dict(
        page=168, scan='1959StephensonBlake_0173.jp2',
        ink=0.6,
        # (its Q shown only before u, its tail running under it: the u's erased, and the gap after Q not used; its 12
        # and 10 point text not read; Union Pearl below)
        lines=[(24, 'ABCDEFGHIJKLMNOPQ'), (24, 'RSTUVWXYZ& 123456789£$'), (24, 'abcdefghijklmnopqrstuvwxyzæœ ﬃ'),
               (18, 'ABCDEFGHIJKLMNOPQ RSTU'), (18, 'VWXYZ& 1234567890£$ ,.:;-!?’'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'), (12, 'ABCDEFGHIJKLMNOPQ RSTUVWXYZ& ,.:;'),
               (12, 'abcdefghijklmnopqrstuvwxyzﬁﬀﬂﬃﬄ 1234567890£'), (12, None),
               (10, 'ABCDEFGHIJKLMNOPQ RSTUVWXYZ& ,.:;-!?’('),
               (10, 'abcdefghijklmnopqrstuvwxyzﬁﬀﬂﬃﬄ 1234567890£$')],
        erase=[(4708, 1136, 4846, 1263), (3991, 2618, 4096, 2717), (3200, 3827, 3286, 3910), (2707, 5083, 2784, 5156)],
        more=True),           # its 10 point text, and Union Pearl, below
    'LondonScript': dict(
        page=169, scan='1959StephensonBlake_0174.jp2',
        ink=0.6, slant=11.5,
        # (its 24 and 14 point lines of ligatures, and 14 point, not read)
        lines=[(48, 'ABCDEFGH'), (48, 'abcdefghijklm'), (36, 'IJKLMNOPQR'), (36, 'nopqrstuvwxyz&'),
               (30, 'STUVWXYZ123456'), (30, 'abcdefghijklmnopqrstu'), (24, 'ABCDEFGHIJKLMNOP'), (24, None),
               (18, 'QRSTUVWXYZ& 1234567890£$'), (18, 'abcdefghijklmnopqrstuvwxyz ,.:;-!?’“”'), (14, None),
               (14, None)],
        erase=[(3305, 6975, 3385, 7165)]),   # (a foundry mark, S.B.&Co., set sideways between & and 1)
    'SaxonBlackLarge': dict(
        page=176, scan='1959StephensonBlake_0181.jp2',
        ink=0.6,
        # (its 72 point measuring as 90, against the same letters in its other sizes)
        lines=[(90, 'ABCD'), (90, 'abcdefgh'), (60, 'EFGHIJK'), (60, 'ijklmnopqrs'), (48, 'LMNOPQR'),
               (48, 'tuvwxyzæœﬁﬂﬀ'), (48, 'ﬃﬄ ,.:;-!?’ 234')],
        touching=[5], part=True),   # (its 48 point y's tail reaching down beside the ligatures below)
    'SaxonBlack': dict(
        page=177, scan='1959StephensonBlake_0182.jp2',
        ink=0.6, capfit=True,
        notflat='ABCDEFGHIJKLMNOPQRSTUVWXYZ',   # (its capitals at their own depths: set by capfit)
        # (its 30 and 24 point measuring as 27 and 22; its 12 point text, and its 10 and 8 point in two columns, not
        # read; its 72, 60 and 48 point on page 176)
        lines=[(36, 'STUVWXYZ&$'), (36, 'abcdefghijklmnopqr'), (27, 'ABCDEFGHIJKLM'),
               (27, 'stuvwxyzæœﬁﬀﬂﬃﬄ ,.:;-!?’'), (22, 'NOPQRSTUVWXYZ12345'), (22, 'abcdefghijklmnopqrstuvwxyzﬁﬀ'),
               (18, 'ABCDEFGHIJKLMNOPQRST'), (18, 'UVWXYZ& 1234567890£$ ,.:;-!?’'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'), (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'),
               (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ 12345678£$'), (12, None), (12, None)],
        more=True),
    'TudorBlack': dict(
        page=178, scan='1959StephensonBlake_0183.jp2',
        ink=0.6, capfit=[0, 1, 2, 6, 8, 10, 13],   # (its 24 point U to Z and 12 point N to Z set by these lines'
        # capitals and figures)
        # (its 14 point measuring as 15, against the same letters in its other sizes)
        lines=[(48, 'ABCDabcde'), (36, 'EFGHIfghijklmn'), (30, 'JKLMNOPQRST'), (30, 'opqrstuvwxyzﬁﬀﬂﬃﬄ'),
               (24, 'UVWXYZ& 123456789£'), (24, 'abcdefghijklmnopqrstuvwx'), (18, 'ABCDEFGHIJKLMNOPQR'),
               (18, 'abcdefghijklmnopqrstuvwxyzæœ'), (15, 'ABCDEFGHIJKLMNOPQRSTUV'),
               (15, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃ')],
        notflat='xz',         # (its x's and z's tails reaching below the baseline)
        more=True,            # its 12 point, in two columns, and 8 and 6 point, below
        # (its hyphen a double one, like =)
        columns=[dict(x=(300, 2900), top=7400,
                      lines=[(12, 'ABCDEFGHIJKLM'), (12, 'abcdefghijklmnopqrst')]),
                 dict(x=(2900, 6000), top=7400,
                      lines=[(12, 'NOPQRSTUVWXYZ'), (12, '1234567890£$ ,.:;-!?’'), (12, 'abcdefghijklmnopqrstu')])]),
    'FestivalText': dict(
        page=179, scan='1959StephensonBlake_0184.jp2',
        ink=0.6, captops=True,
        notflat='xzABDEFHIKLMNPRTXZ',   # (its x's and z's tails, and all its capitals' curls, reaching below the line)
        # (its superior st nd rd th and o'c sorts erased; its 12 point R missing from the page; its 12 point text and
        # 10 point not read)
        lines=[(36, 'ABCDEFGHIJKL'), (36, 'abcdefghijklmnopqrstuvw'), (30, 'MNOPQRSTUVWXYZ'),
               (30, 'xyz & 1234567890£'), (24, 'ABCDEFGHIJKLMNOPQ'), (24, 'abcdefghijklmnopqrstuvwxyz'),
               (18, 'RSTUVWXYZ& 1234567890£$ ,.:;-!'), (18, 'abcdefghijklmnopqrstuvwxyz ?’('),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), (14, 'abcdefghijklmnopqrstuvwxyz 1234567890£$'),
               (12, 'ABCDEFGHIJKLMNOPQSTUVWXYZ& ,.:;-!?’('), (12, 'abcdefghijklmnopqrstuvwxyz 1234567890£$'),
               (12, None)],
        erase=[(1402, 3052, 2906, 3513), (4590, 4307, 5345, 4676), (3900, 5353, 4910, 5639), (3272, 6283, 4090, 6499),
               (3043, 7114, 3785, 7301)],
        more=True),
    'AncientBlack': dict(
        page=180, scan='1959StephensonBlake_0185.jp2',
        ink=0.6, capfit=[0, 7, 14],   # (its lines of capitals alone set by the depths of those on lines 0, 7 and 14)
        # (its 30 point measuring as 27, and its 12 point lower case as 13, against the same letters in its other
        # sizes; its alternate t, with a long hairline curl, erased: on its 24 and 10 point lines)
        lines=[(48, 'ABCDabcdef'), (36, 'EFGHIJKLM'), (36, 'ghijklmnopqrstuvx'), (27, 'NOPQRSTUVWX'),
               (27, 'abcdefghijklmnopqrstuvw'), (24, 'ABCDEFGHIJKLMN'), (24, 'abcdefghijklmnopqrs tuvwxyz'),
               (18, 'OPQRSTUVWXYZ& 123456789'), (18, 'abcdefghijklmnopqrstuvwxyzﬁﬀﬂﬃﬄ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVW'), (14, 'abcdefghijklmnopqrstuvwxyzﬁﬀﬂ' + CT + 'ﬆ 24567890£')],
        erase=[(3725, 5410, 3884, 5760), (3490, 8505, 3560, 8651)],
        pieces=True,          # (its 14 point 5's flag printed apart)
        more=True,            # its 12 and 10 point, in two columns, below
        columns=[dict(x=(300, 2950), top=7990,
                      lines=[(12, 'ABCDEFGHIJKM'), (12, 'NOPQRSTUVWX'), (13, 'abcdefghijklmnopqrstuv')]),
                 dict(x=(2950, 6000), top=7990,
                      lines=[(10, 'ABCDEFGHIJKLMNO'), (10, 'PQRSTUVWXYZ&'), (10, 'abcdefghijklmnopqrstuvwxyz ﬁﬀﬂ'),
                             (10, 'ﬃﬄ' + CT + 'ﬆ 1234567890£ ,.:;-!?’')])]),
    'Bologna': dict(
        page=181, scan='1959StephensonBlake_0186.jp2',
        ink=0.6, oldstyle=True,
        # (its 36 point Titling's capitals, cut to fill the body, measuring as 46, against the same letters in its
        # other sizes; its 's sort erased; its hyphen a wavy one, like ~)
        lines=[(46, 'ABCDEFGHIJ'), (46, 'KLMNOPQRS'), (36, 'TUVWXYZÆŒ&'), (36, Qu + QU + ' 1234567890£'),
               (36, 'abcdefghijklmnopqrst'), (24, 'ABCDEFGHIJKLMNOPQRS'), (24, 'TUVWXYZ' + QU + Qu + '& 123456£'),
               (24, 'abcdefghijklmnopqrstuvwxyzﬁﬀﬂ'), (18, 'ABCDEFGHIJKLMNOPQRSTUV'),
               (18, 'WXYZÆŒ' + QU + Qu + '& 1234567890£$'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ'), (14, QU + Qu + '& 1234567890£$'),
               (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ ,.:;-!?’—([')],
        erase=[(4186, 8428, 4282, 8653)]),
    'Typewriter': dict(
        page=182, scan='1959StephensonBlake_0187.jp2',
        ink=0.6,
        lines=[],
        pieces=True,          # (its % and " printed in pieces)
        more=True,            # (the page's other two typewriter faces, below)
        # read as a full-width column from its heading down, its capitals' line shorter than a line of type
        columns=[dict(x=(0, 10000), top=900,
                      lines=[(10, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ& 1234567890£$'), (10, 'abcdefghijklmnopqrstuvwxyz ,.:;-!?’%/"')]
                      + [(10, None)] * 10)]),
    'TypewriterNo2': dict(
        page=182, scan='1959StephensonBlake_0187.jp2',
        ink=0.6, pieces=True,
        lines=[],
        more=True,            # (the page's 10 point above, and No. 3 below)
        # (its struck-through "and", beside its figures, erased)
        erase=[(4140, 4011, 4490, 4201)],
        columns=[dict(x=(0, 10000), top=3300,
                      lines=[(12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'), (12, 'abcdefghijklmnopqrstuvwxyz'),
                             (12, '1234567890£$ ,.:;-!?’( %/"')] + [(12, None)] * 8)]),
    'TypewriterNo3': dict(
        page=182, scan='1959StephensonBlake_0187.jp2',
        ink=0.6, pieces=True,
        lines=[],
        more=True,            # (the page's other two typewriter faces, above)
        # (its struck-through a, after its @, erased; its quotes straight)
        erase=[(4138, 6764, 4262, 6955)],
        columns=[dict(x=(0, 10000), top=6200,
                      lines=[(12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'), (12, 'abcdefghijklmnopqrstuvwxyz'),
                             (12, '1234567890£$ ,.:;-!?’"( %/@')] + [(12, None)] * 8)]),
    'UnionPearl': dict(
        page=168, scan='1959StephensonBlake_0173.jp2',
        ink=0.6, slant=14.25, pieces=True, kerned=True,   # (its capitals' dots printed apart; its Q's tail under the R)
        lines=[],
        more=True,            # (Recherché, above)
        # (its second forms as swashes; its text not read)
        columns=[dict(x=(0, 10000), top=6780,
                      lines=[(22, 'ABCDEF' + SW['F'] + 'G' + SW['G'] + 'HIJKLMNO'),
                             (22, 'PQRST' + SW['T'] + 'UVWXYZ' + Qu + '&,.')])]),
    'UnionPearlLower': dict(
        page=168, scan='1959StephensonBlake_0173.jp2',
        ink=0.7, slant=14.25,   # (its hairlines broken at a lighter reading)
        lines=[],
        more=True,            # (Recherché, and Union Pearl's capitals, above)
        # Union Pearl's lower case, read as a face of its own: its sorts apart, unlike its capitals' kerned ones
        columns=[dict(x=(0, 10000), top=7540,
                      lines=[(22, 'ab' + SW['b'] + 'cd' + SW['d'] + 'efgh' + SW['h'] + 'ijkl' + SW['l'] + 'mnopqrsſtuvwxyz'
                              + LONG['ſh'] + 'ﬅ' + SW['ſ'])])]),
    'Cheltenham': dict(
        page=40, scan='1959StephensonBlake_0043.jp2',
        ink=0.6,
        lines=[(36, 'ABCDEF abcdefgh'), (30, 'GHIJKLMNOPQRS'), (30, 'ijklmnopqrstuvwxyzæœﬁﬀ'),
               (24, 'TUVWXYZÆŒ' + Qu + '&AB'), (24, 'ﬂﬃﬄ' + CT + 'ﬆ 1234567890£$ ,.:;!?’'),
               (18, 'ABCDEFGHIJKLMNOPQRSTU'), (18, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬄﬃ'),
               (14, 'ABCDEFGHIJKLMNOPQRSTUVWX'), (14, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ' + CT + 'ﬆ 1234'),
               (12, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒ&'), (12, 'abcdefghijklmnopqrstuvwxyzæœﬁﬀﬂﬃﬄ' + CT + 'ﬆ' + Qu),
               (12, '1234567890£$ ,.:;-!?’([' + SW['¶'] + '¶')],
        more=True),           # 10 to 6 point, below
    'CaslonOldFaceItalic': dict(
        page=31, scan='1959StephensonBlake_0034.jp2',
        ink=0.7, kerned=True, oldstyle=True, slant=16.5,     # degrees: 16-17 on its capitals' lines
        # each swash capital and alternate lower-case letter beside its plain form
        lines=[(14, ''.join(c + SW[c] if c in 'ABCDEGJKMN' else c for c in 'ABCDEFGHIJKLMNO')),
               (14, ''.join(c + SW[c] if c in 'PRTVY' else c for c in 'PQRSTUVWXYZÆŒ') + QU + '&'),
               (14, ''.join(c + SW[c] if c in 'hkvw' else c for c in 'abcdefghijklmnopqrstuvwxyzæœ')
                + 'ﬁﬀﬂﬃﬄ' + CT + Qu),
               (14, '1234567890£$ ,.:;-!?’('),
               (14, None),    # its captions
               (14, ' '.join(['ſ', LONG['ſb'], SW['ſh'], LONG['ſh'], LONG['ſi'], LONG['ſl'], LONG['ſk'], LONG['ſt'],
                              FF_OLD, LONG['ſſi'], LONG['ſſl']] + [LINING[d] for d in '1234567890']))],
        more=True),           # its 12 to 6 point, below
}
