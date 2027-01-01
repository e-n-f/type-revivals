"""Where every face's text is on the scans.

A face's block is (scan, (x0, x1, y0, y1), pitch, lines, opts): the box in pixels of the scan around the
face's sample, the face's pitch (characters to the inch) and the text of its lines in order.  In a text, '◊'
marks a character that is read but not used.  Spaces don't need to be exact: the reader finds each word's cells
from where its ink is.

The source is Olympia Werke's brochure "Olympia Type Specimens" (Schriftproben, Wilhelmshaven, 1960s),
archive.org olympia-type-specimens_202311, at 300 dpi: P[n] is the scan of its page n
(scans/olympia-<n>.jp2).  Page 1 sets seven faces side by side, each with a sentence, its alphabets and its
signs and figures; each of pages 2-26 is one face's: its number and name, its keyboard (Tastatur), shift
(Umschaltung) and pitch (Teilung, in mm), a paragraph about Olympia, and its keyboard, the unshifted keys on
the left and the shifted on the right.  The German keyboards have no 0: the typists used the O (in "150",
"7100"), read here as neither.
"""

UC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LC = 'abcdefghijklmnopqrstuvwxyz'
X = '◊'                                  # a character read but not used (a 0 typed as O; DM; the ½'s 1/)

P = {n: f'olympia-{n:04d}.jp2' for n in range(1, 27)}
RESAMPLE = {s: 2.0 for s in P.values()}  # (300 dpi: read at 600)


def mm(t): return 25.4 / t               # characters to the inch, from the pitch in mm


# The paragraph, as most pages type it: "In mehr als" or "In über"; on a keyboard without umlauts (the
# American and the telegraph ones) with ae, ue; in capitals on a telegraph face
PARA = ['In mehr als 15◊ Ländern, also fast in der ganzen Welt,',
        'wohnen OLYMPIA-Freunde. Überall lobt man immer wieder',
        'die ausgereifte Konstruktion, die hervorragende Quali-',
        'tät und die einmaligen Schreibeigenschaften der neuen',
        'OLYMPIA-Schreibmaschine. Alle Teile werden im eigenen',
        'Werk entwickelt und hergestellt - sogar die Schriften.']


def para(ueber=False, umlauts=True, caps=False):
    t = list(PARA)
    if ueber: t[0] = t[0].replace('mehr als', 'über')
    if not umlauts: t = [s.replace('ä', 'ae').replace('Ü', 'Ue') for s in t]
    return [s.upper() for s in t] if caps else t


def head(no, name, kb='71◊◊', pitch='', shift='7,6 mm'):
    return [f'Schriftart {no} {name}', f'Tastatur {kb} Umschaltung {shift} Teilung {pitch}']


# The keyboards: unshifted keys, then shifted, on each of four rows
K7100 = ['1 2 3 4 5 6 7 8 9 = ß ´ ; " ◊ % & ( ) _ § / : `',
         'q w e r t z u i o p ü + Q W E R T Z U I O P Ü ◊',
         'a s d f g h j k l ö ä $ A S D F G H J K L Ö Ä £',
         "y x c v b n m , . - Y X C V B N M ? ! '"]
K7002 = ['1 2 3 4 5 6 7 8 9 = ß ´ ; " / % & ( ) _ § + : `',
         'q w e r t z u i o p ü º Q W E R T Z U I O P Ü ◊',
         'a s d f g h j k l ö ä ◊ A S D F G H J K L Ö Ä *',
         "y x c v b n m , . - Y X C V B N M ? ! '"]
K7333 = ['1 2 3 4 5 6 7 8 9 = ß ² ; " / % & ( ) _ § + : ³',
         'q w e r t z u i o p ü Ø Q W E R T Z U I O P Ü ·',
         'a s d f g h j k l ö ä ▭ A S D F G H J K L Ö Ä □',
         "y x c v b n m , . - Y X C V B N M ? ! '"]
K7382 = ['1 2 3 4 5 6 7 8 9 0 - ! + " # $ % _ & \' ( ) * =',
         'q w e r t y u i o p ½ ÷ Q W E R T Y U I O P ¼ °',
         'a s d f g h j k l ; ¢ ^ A S D F G H J K L : @ ◊',
         'z x c v b n m , . / Z X C V B N M , . ?']
K7416 = ['1 2 3 4 5 6 7 8 9 ( ) /',
         'Q W E R T Y U I O P - ≡',
         "A S D F G H J K L Ñ : '",
         'Z X C V B N M , . ?']
# (95: the unshifted keys type the capitals too; its zero, after the 9, has a stroke)
K7529 = ['1 2 3 4 5 6 7 8 9 0 ¨ ´ ; " ◊ % & ( ) _ § * ~ `',
         'Q W E R T Y U I O P ≡ + Q W E R T Y U I O P ≡ ◊',
         'A S D F G H J K L : = $ A S D F G H J K L ° / £',
         "Z X C V B N M , . - Z X C V B N M ? ! '"]
K17007 = ['1 2 3 4 5 6 7 8 9 = ß ´ ; " / % & ( ) _ § + : `',
          'q w e r t z u i o p ü Q W E R T Z U I O P Ü',
          'a s d f g h j k l ö ä A S D F G H J K L Ö Ä',
          "y x c v b n m , . - Y X C V B N M ? ! '"]

# The lower-case keys of the Versalien faces type small capitals, read as the lower case
VERSALIEN = ['Das grosse und das kleine Alphabet der Schriftart 3{n}',
             '(Versalien-{name}), einer Blockschrift, sind im Schrift-',
             'charakter gleich und sind nur in ihrer Grösse verschie-',
             'den. Es ist also möglich, ALLEIN MIT DEN GROSSBUCHSTA-',
             'BEN ODER NUR mit den Kleinbuchstaben zu schreiben.']

# Page 1: a sentence, the capitals and &, the lower case with ß, the signs and figures
def p1(sentence):
    return [sentence, ' '.join(UC) + ' &', ' '.join('abcdefghijklmnopqrs') + ' ß ' + ' '.join('tuvwxyz'),
            ', . - ? ! \' ; " / % ( ) _ § + : ´`= 1 2 3 4 5 6 7 8 9']


def page(n, box, pitch, texts, opts=None):
    # (page 1's lines of signs and old-style figures: their feet up to a cap height apart)
    return (P[n], box, mm(pitch), texts, dict(ref='all', **({'join': 1.4} if n == 1 else {}), **(opts or {})))


FACES = {
    'Diamant': [page(2, (680, 1915, 860, 2095), 1.8, head(1, 'Diamant', pitch='1,8 mm') + para() + K7100),
                page(1, (370, 2095, 2900, 3195), 1.8, p1(f'Machines {X} Ecrire Olympia - Qualit{X} Olympia'))],
    'KleineRaumspar': [page(3, (795, 1850, 930, 2160), 1.5,
                            head(2, 'Kleine Raumspar', shift='7,6', pitch='1,5') + para() + K7100)],
    'SchmaleDiamant': [page(4, (800, 1860, 955, 2000), 1.5, head(3, 'Schmale Diamant', pitch='1,5 mm') + para() + K7100)],
    'Raumspar': [page(5, (850, 1830, 930, 2140), 1.5, head(4, 'Raumspar', pitch='1,5 mm') + para() + K7100)],
    'Perl': [page(6, (550, 2100, 830, 2225), 2.3, head(8, 'Perl', pitch='2,3 mm') + para() + K7100),
             page(1, (370, 2095, 2050, 2365), 2.3, p1('Olympia-Schreibmaschinen - Olympia Qualität'))],
    'KleinPica': [page(7, (430, 2180, 905, 2250), 2.6, head(12, 'Klein-Pica', pitch='2,6 mm') + para() + K7100),
                  page(1, (370, 2095, 365, 690), 2.6, p1('Olympia-Schreibmaschinen - Olympia Qualität'))],
    'GrossPica': [page(8, (410, 2175, 860, 2200), 2.6, head(f'2{X}', 'Groß Pica', pitch='2,6 mm') + para() + K7100),
                  page(1, (370, 2095, 1605, 1935), 2.6, p1(f'M{X}quinas de Escribir Olympia - Calidad Olympia'))],
    'Plakatschrift': [page(9, (450, 2215, 595, 2575), 2.6,
                           head(28, 'Plakatschrift', kb=f'7{X}{X}2', pitch='2,6 mm') + para(ueber=True) + K7002)],
    'VersalienPerl': [page(10, (535, 2130, 895, 2450), 2.3,
                           head(f'3{X}', 'Versalien-Perl', shift='7,6', pitch='2,3') + para() + K7100 +
                           [VERSALIEN[0].format(n=X)] + [VERSALIEN[1].format(name='Perl')] + VERSALIEN[2:])],
    'KleinCursiv': [page(11, (435, 2195, 900, 2225), 2.6, head(31, 'Klein-Cursiv', pitch='2,6 mm') + para() + K7100),
                    page(1, (370, 2095, 1210, 1530), 2.6, p1(f'Machines {X} Ecrire Olympia - Qualit{X} Olympia'))],
    'VersalienPica': [page(12, (410, 2210, 790, 2565), 2.6,
                           head(32, 'Versalien-Pica', shift='7,6', pitch='2,6') + para() +
                           [K7100[0][:-2]] + K7100[1:] +                            # (its ` didn't print)
                           [VERSALIEN[0].format(n=2)] + [VERSALIEN[1].format(name='Pica')] + VERSALIEN[2:])],
    'NormenFeinlinie': [page(13, (495, 2070, 770, 2365), 2.3,
                             head(f'4{X}', 'Normen-Feinlinie', kb='7382', pitch='2,3 mm') + para(umlauts=False) + K7382)],
    'NormenPerl': [page(14, (550, 2125, 950, 2290), 2.3,
                        ['Schriftart 41 Normen-Perl', 'Tastatur 7333 Normen-Schriftart', 'Umschaltung 7,6 Teilung 2,3']
                        + para() + K7333)],
    'NormenPica': [page(15, (430, 2210, 950, 2260), 2.6, head(43, 'Normen Pica', kb='7333', pitch='2,6 mm') + para() + K7333)],
    'CongressPica': [page(16, (410, 2140, 985, 2150), 2.6, head(83, 'Congress-Pica', pitch='2,6 mm') + para() + K7100),
                     # (page 1's + : ´ ` =, crossed out by a pen stroke: not read)
                     page(1, (370, 2095, 785, 1105), 2.6, p1('Olympia Typewriters - Olympia Quality')[:3] +
                          [f', . - ? ! \' ; " / % ( ) _ § {X * 4} {X} {X} 1 2 3 4 5 6 7 8 9'])],
    'CongressPerl': [page(17, (535, 2090, 880, 2270), 2.3, head(84, 'Congress-Perl', pitch='2,3 mm') + para() + K7100),
                     page(1, (370, 2095, 2470, 2790), 2.3, p1('Olympia-Typewriters - Olympia Quality'))],
    # (Schmale Perl's from right of a speck of the page before its keyboard's y)
    'SchmalePerl': [page(18, (565, 2070, 920, 2250), 2.3, head(87, 'Schmale Perl', pitch='2,3 mm') + para() + K7100)],
    'SchmaleCursiv': [page(19, (565, 2140, 995, 2235), 2.3, head(89, 'Schmale Cursiv', pitch='2,3 mm') + para() + K7100)],
    'NormenDiamant': [page(20, (695, 1945, 875, 2105), 1.8, head(f'9{X}', 'Normen Diamant', pitch='1,8 mm') + para() + K7100)],
    'CongressModernPica': [page(21, (415, 2180, 910, 2230), 2.6,
                                head(91, 'Congress-Modern-Pica', pitch='2,6 mm') + para() + K7100)],
    'CursivCongressPica': [page(22, (440, 2185, 810, 2205), 2.6,
                                head(93, 'Cursiv-Congress-Pica', pitch='2,6 mm') + para() + K7100)],
    'Telegraphie': [page(23, (390, 2155, 900, 2305), 2.6, ['SCHRIFTART 94 TELEGRAPHIE', 'TASTATUR 7416 TEILUNG 2,6 MM']
                         + para(umlauts=False, caps=True) + K7416)],
    'TelegraphieDoppelalphabet': [page(24, (415, 2185, 810, 2360), 2.6,
                                       ['SCHRIFTART 95 TELEGRAPHIE-DOPPELALPHABET',
                                        'TASTATUR 7529 UMSCHALTUNG 7,6 MM TEILUNG 2,6 MM']
                                       + para(umlauts=False, caps=True) + K7529)],
    'PicaSpezial': [page(25, (435, 2165, 1040, 2230), 2.6,
                         head(97, 'Pica Spezial', kb=f'17{X}{X}7', shift='6,6 mm', pitch='2,6 mm') + para() + K17007)],
    'CongressModernPerl': [page(26, (575, 2130, 825, 2195), 2.3,
                                head(98, 'Congress-Modern-Perl', pitch='2,3 mm') + para() + K7100)],
}
# Faces whose lower-case keys type small capitals; faces of capitals only
SMALL_CAPS = {'VersalienPerl', 'VersalienPica'}
CAPS_ONLY = {'Telegraphie', 'TelegraphieDoppelalphabet'}
