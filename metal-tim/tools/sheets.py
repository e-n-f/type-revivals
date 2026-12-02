"""Where every glyph is on the specimen cards.

The fonts are traced from Johannes Wagner's cards (Jowa 73, 74, 75).  A few characters that Wagner's
type lists don't show come from the Bauersche Giesserei's cards of the same design (BG 121, 122, 123).

Groups are numbered by segment.group() within each box, left to right
(see `python3 tools/extract.py contact`).  A glyph is a list of references "box.group", whose
components are merged; "box.group:i,j" takes only the group's components i, j (in order of their
left edges), for letters that overlap their neighbours on the card (the italic ij).
"""
LC = 'abcdefghijklmnopqrstuvwxyz'
UC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
FIG = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'zero']
ACC = ['aacute', 'agrave', 'acircumflex', 'eacute', 'egrave', 'ecircumflex', 'edieresis',
       'iacute', 'igrave', 'icircumflex', 'idieresis', 'oacute', 'ograve', 'ocircumflex',
       'uacute', 'ugrave', 'ucircumflex', 'ccedilla', 'ae', 'oe',
       'Eacute', 'Egrave', 'Ecircumflex', 'Edieresis', 'Ccedilla', 'AE', 'OE']
LIGS = ['f_f', 'f_i', 'f_l', 'f_f_i', 'f_f_l']

def seq(names, box, start=0):
    return {n: [f'{box}.{start + i}'] for i, n in enumerate(names)}

# ---------------------------------------------------------------- Times normal, Jowa 73
REGULAR = dict(
    scan='53151927386_93b9c73ccf_o.jpg',
    boxes=[(300, 2440, 9600, 2930), (300, 3050, 9600, 3530), (300, 3600, 9600, 4130), (300, 4780, 6000, 5040)],
    glyphs={},
)
g = REGULAR['glyphs']
g.update(seq(LC, 0)); g.update(seq(['adieresis', 'odieresis', 'udieresis'] + LIGS + ['germandbls'], 0, 26))
g.update(seq(UC, 1))
g.update(seq(['Adieresis', 'Odieresis', 'Udieresis'] + FIG + ['ampersand', 'period', 'comma', 'colon',
              'semicolon', 'hyphen', 'quoteright', 'parenleft', 'bracketleft', 'exclam', 'question',
              'section', 'asterisk', 'dagger', 'emdash'], 2))
g['guillemotleft'] = ['2.28', '2.29']
g.update(seq(['acc.' + a for a in ACC], 3))

# ---------------------------------------------------------------- Times halbfett, Jowa 74
BOLD = dict(
    scan='53151927361_d83ebbc8b8_o.jpg',
    boxes=[(300, 2380, 9600, 2860), (300, 2980, 9600, 3460), (300, 3520, 9600, 4060), (300, 4720, 6000, 4975)],
    glyphs={},
)
g = BOLD['glyphs']
g.update(seq(LC, 0)); g.update(seq(['adieresis', 'odieresis', 'udieresis'] + LIGS + ['germandbls'], 0, 26))
g.update(seq(UC, 1))
g.update(seq(['Adieresis', 'Odieresis', 'Udieresis'] + FIG + ['ampersand', 'period', 'comma', 'colon',
              'semicolon', 'hyphen', 'quoteright', 'parenleft', 'bracketleft',
              'section', 'asterisk', 'dagger', 'emdash'], 2))
g['guillemotleft'] = ['2.26', '2.27']
g.update(seq(['acc.' + a for a in ACC], 3))

# ---------------------------------------------------------------- Times kursiv, Jowa 75
ITALIC = dict(
    scan='53152130939_1020b1bdc8_o.jpg',
    boxes=[(300, 2400, 9600, 2880), (300, 3000, 9600, 3470), (300, 3560, 9600, 4080), (300, 4720, 6000, 4990)],
    glyphs={},
)
g = ITALIC['glyphs']
g.update(seq('abcdefgh', 0)); g['i'] = ['0.8:0,2']; g['j'] = ['0.8:1,3']
g.update(seq('klmnopqrstuvwxyz', 0, 9))
g.update(seq(['adieresis', 'odieresis', 'udieresis'] + LIGS + ['germandbls'], 0, 25))
g.update(seq(UC, 1))
g.update({'Adieresis': ['2.0', '2.1'], 'Odieresis': ['2.2'], 'Udieresis': ['2.3']})   # Ä's right dot is a group of its own
g.update(seq(FIG + ['ampersand', 'period', 'comma'], 2, 4))
g.update({'colon': ['2.17', '2.18'], 'semicolon': ['2.19', '2.20']})
g.update(seq(['hyphen', 'quoteright', 'parenleft', 'bracketleft'], 2, 21))
g.update({'exclam': ['2.25', '2.26'], 'question': ['2.27', '2.28']})
g.update(seq(['section', 'asterisk', 'dagger', 'emdash'], 2, 29))
g['guillemotleft'] = ['2.33', '2.34']
acc = {}; i = 0
for a in ACC:
    if a in ('iacute', 'idieresis'):
        acc['acc.' + a] = [f'3.{i}', f'3.{i + 1}']; i += 2
    else:
        acc['acc.' + a] = [f'3.{i}']; i += 1
g.update(acc)

# ---------------------------------------------------------------- Bauersche Giesserei, BG 121-123
# Characters that only the Bauer cards show: the German quotation marks „ ”, the middle dot, and the
# bold's ! and ?.  Each card is scaled by its own cap height and goes into the style named by `into`.
BG_REGULAR = dict(
    scan='53152381293_6578bc82c3_o.jpg', into='Regular',
    boxes=[(300, 2430, 9600, 3030), (300, 3030, 9600, 3620), (300, 3620, 9600, 4250)],
    glyphs={'periodcentered': ['2.12'], 'quotedblbase': ['2.21', '2.22'], 'quotedblright': ['2.23', '2.24'],
            },
    capref={'H': ['1.7'], 'E': ['1.4'], 'F': ['1.5'], 'I': ['1.8'], 'L': ['1.11'], 'T': ['1.19']},
)
BG_BOLD = dict(
    scan='53151884756_2f085fd8e3_o.jpg', into='Bold',
    boxes=[(300, 2420, 9600, 3020), (300, 3020, 9600, 3600), (300, 3600, 9600, 4250)],
    glyphs={'periodcentered': ['2.12'], 'exclam': ['2.19'], 'question': ['2.20'],
            'quotedblbase': ['2.21', '2.22'], 'quotedblright': ['2.23', '2.24']},
    capref={'H': ['1.7'], 'E': ['1.4'], 'F': ['1.5'], 'I': ['1.8'], 'L': ['1.11'], 'T': ['1.19']},
)
BG_ITALIC = dict(
    scan='53151307967_cdf0939c92_o.jpg', into='Italic',
    boxes=[(300, 2440, 9600, 2960), (300, 2960, 9600, 3570), (300, 3570, 9600, 4120)],
    glyphs={'periodcentered': ['2.12'], 'quotedblbase': ['2.25', '2.26'], 'quotedblright': ['2.27', '2.28'],
            },
    capref={'H': ['1.7'], 'E': ['1.4'], 'F': ['1.5'], 'I': ['1.8'], 'L': ['1.11'], 'T': ['1.19']},
)

SHEETS = {'Regular': REGULAR, 'Italic': ITALIC, 'Bold': BOLD,
          'BG-Regular': BG_REGULAR, 'BG-Italic': BG_ITALIC, 'BG-Bold': BG_BOLD}
STYLES = ['Regular', 'Italic', 'Bold']

# ---------------------------------------------------------------- display lines (for spacing)
# (scan, [((y0, y1) band of the line, text)]) in the middle column, x 3650-7900, 12-48 p.
DISPLAY = {
    'Regular': ('53151927416_5f56a6ec80_o.jpg', [
        ((560, 780), 'Heute: Spezialitäten für den Feinschmecker'),
        ((1120, 1330), 'Berufsschule für Gartenbau in Frankfurt'),
        ((1710, 1990), 'Zur Weinlese nach Frankreich'),
        ((2350, 2740), 'Ferientage im Spätherbst'),
        ((3080, 3510), 'Musik für junge Leute'),
        ((3920, 4360), 'Handelsakademie'),
        ((4720, 5240), 'Hans im Glück'),
        ((5720, 6400), 'Rosemarie')]),
    'Bold': ('53151927366_9e5560ea50_o.jpg', [
        ((430, 660), 'Eröffnung des Modesalons Elvira am Kreuztor'),
        ((950, 1250), 'Die Schlösser und Burgen in Österreich'),
        ((1590, 1860), 'Große Fortschritte der Technik'),
        ((2220, 2610), 'Entstehung der Schriften'),
        ((2930, 3290), 'Erlebnisse in Jordanien'),
        ((3710, 4220), 'Sportler des Jahres'),
        ((4560, 5070), 'Ferien am Meer'),
        ((5520, 6200), 'Hafenfahrt')]),
    'Italic': ('53151927331_f289f46b78_o.jpg', [
        ((340, 580), 'Schöne Ferientage an der italienischen Riviera'),
        ((890, 1150), 'Ausstellung moderner Malerei und Plastik'),
        ((1440, 1780), 'Die Fortschritte der Flugtechnik'),
        ((2090, 2420), 'Ferienreise in den Orient'),
        ((2810, 3240), 'Winzerfest an der Mosel'),
        ((3590, 4030), 'Karneval am Rhein'),
        ((4450, 4980), 'Bühne und Film'),
        ((5460, 6140), 'Tanzmusik')]),
}

def runs(style):
    """runs of the type list set solid, as glyph names in order (the a-z run first: it is the reference)"""
    G = SHEETS[style]['glyphs']
    R = [list(LC), list(UC), [f for f in FIG], ['adieresis', 'odieresis', 'udieresis'],
         ['Adieresis', 'Odieresis', 'Udieresis'], [l for l in LIGS]]
    return [[n for n in r if n in G] for r in R]

# ---------------------------------------------------------------- printing defects
PATCHES = {}

# ---------------------------------------------------------------- the Bauer cards' letters and figures
# For comparison with Wagner's (tools/compare_bg.py); those that differ are kept as alternates (ALTERNATES).
BG_REGULAR['glyphs'].update(seq(['f_f.bg', 'f_i.bg', 'f_l.bg'], 0, 29))
BG_ITALIC['glyphs'].update(seq(['f_f.bg', 'f_i.bg', 'f_l.bg'], 0, 28))
for S in (BG_REGULAR, BG_BOLD):
    S['glyphs'].update(seq([c + '.bg' for c in LC], 0))
    S['glyphs'].update(seq([c + '.bg' for c in 'ABCDEFGHIJKLMNOPQRSTUVW'], 1))
    S['glyphs'].update(seq([c + '.bg' for c in 'XYZ'], 2, 29))
    S['glyphs'].update(seq([f + '.bg' for f in FIG] + ['ampersand.bg'], 2))
g = BG_ITALIC['glyphs']
g.update(seq([c + '.bg' for c in 'abcdefgh'], 0)); g['i.bg'] = ['0.8:0,2']; g['j.bg'] = ['0.8:1,3']
g.update(seq([c + '.bg' for c in 'klmnopqrstuvwxyz'], 0, 9))
g.update(seq([c + '.bg' for c in UC], 1))
g.update(seq([f + '.bg' for f in FIG] + ['ampersand.bg'], 2))

# The Bauer letters that are drawn differently from Wagner's, not merely printed differently
# (tools/compare_bg.py): they go into the fonts as <name>.ss01, stylistic set 1, with the ligatures that
# hold the f.  Roman: an f with a smaller hook and a shorter crossbar, a narrower g with a deeper lower
# bowl, and a j whose tail is shorter and hardly turns back under the line.  Italic: an f with shorter
# tails above and below, and a j with a differently drawn tail.  The bold's letters are the same on both
# cards.
ALTERNATES = {'Regular': ['f', 'g', 'j', 'f_f', 'f_i', 'f_l'], 'Italic': ['f', 'j', 'f_f', 'f_i', 'f_l'], 'Bold': []}
