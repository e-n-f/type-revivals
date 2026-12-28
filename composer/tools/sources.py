"""What is where on the scans of IBM's "Selectric Composer Type Style Portfolio", and what it says.

Each specimen in the portfolio is one size of one style, under a heading such as "11 Pt. Press Roman Medium"
and its element's code, PR-11-M: its character set in three lines, then a paragraph set three times (solid,
1 point leaded, 2 point leaded). CATALOG lists the specimens: their codes, pages and the rows of the rules under
their headings; tools/layout.py finds each one's blocks of text from there (tools/blocks.json). FACES gathers
them by style: the blocks to read, each (scan, box, lines, size), the box x0, y0, x1, y1 in pixels of the scan
and the lines what its lines of type say, top to bottom.
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))


def scan(page):
    return f'composer-portfolio-{page:04d}.jp2'


# the character set of almost every face, in three lines
CHARSET = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ',
           'abcdefghijklmnopqrstuvwxyz',
           '1234567890$.,-‘’:;!?*½¼¾–()[]=†/+%&@']
# Copperplate Gothic's: capitals only, and signs for forms. The characters in the private use area are ones no
# Unicode character answers for (bars and rules of several weights, which print touching or apart, a double bar, a pair of
# arrowheads): read, for the widths
# of their neighbours, but not made into glyphs
P = [chr(0xE000 + i) for i in range(10)]
COPPERPLATE = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ',
               f'1234567890-$†®◆{P[0]}▢°▭£√▫■●★+[=]?¢',
               f'*‡|{P[1]}{P[2]}{P[3]}□’.;!{P[6]}{P[4]}%/&‗(){P[5]}@§¶#,.:']

# each face's paragraph at its largest size, as its specimens break it into lines (the same for every style of
# a face at a size: the styles share their widths)
TEXT = {
    'AR-12': ['Aldine Roman has a delicate beauty of letter',
              'which makes it an outstanding face. It has an',
              'even balance throughout between thick and',
              'thin lines. Because of its strong visual appeal,',
              'Aldine Roman can be employed as a text type',
              'face for an extensive variety of applications.'],
    'BA-11': ['Baskerville has a distinguishable graphic style',
              'that is characterized by its contrasting weights',
              'and graceful, rounded construction. This type',
              'face, with its easily read characters, is widely',
              'used for many types of advertising material as',
              'well as being adaptable for text composition.'],
    'B-12': ['Bodoni Book is a dignified, clearly delineated',
             'type face. It is particularly characterized by',
             'sharply contrasting broad and narrow lines.',
             'Its serifs are also clearly marked, highlighting',
             'perfectly even lines. The vertical line of each',
             'letter indicates it is definitely a modern face.'],
    'C-11': ['Century is a fine, legible face characterized by',
             'its harmonious balance, which helps produce',
             'a clear, clean type impression. Because of its',
             'graphic appeal, this type face has been widely',
             'used for advertising matter as well as manuals,',
             'textbooks and periodicals that print the news.'],
    'CN-10': ['Classified News is a clearly defined sans-serif',
              'type face. The strong vertical accent of each',
              'letter gives it a distinctly modern appearance.',
              'Its sharp, clean look stands out, making it a',
              'popular type style for subheads and captions.',
              'Because of its readability, Classified News can',
              'be used with equally good effect as text type.'],
    'CG-12': ['COPPERPLATE GOTHIC HAS A DISTINCT',
              'STYLE THAT COMMANDS ATTENTION.',
              'IT IS IDEALLY SUITED FOR MATERIAL',
              'WHICH REQUIRES AN AUTHORITATIVE',
              'EFFECT AND THE VISUAL IMPRESSION',
              'OF ELEGANCE AND REFINED DIGNITY.'],
    'J-11': ['Journal Roman derives its character from the',
             'finely designed proportions of this classic face.',
             'This distinctive font is well adapted for book',
             'composition. Its letter-forms, and eccentric',
             'calligraphic portrayal of its italic face, serve to',
             'create an impression of lasting attractiveness.'],
    'PR-11': ['Press Roman is a practical type face featuring',
              'excellent form and clarity. Characteristically,',
              'Press Roman has no pronounced thick or thin',
              'lines as found frequently in other type faces.',
              'It is a sturdily constructed face, rich in feeling,',
              'that can be employed for numerous purposes.'],
    'P-12': ['Pyramid is a uniquely designed type face with',
             'a square serif. Because of its ability to hold',
             'the reader’s attention, it lends itself especially',
             'well to material requiring emphasis. Although',
             'it is often used to designate subheads, it can',
             'be used with equally good effect as text type.'],
    'T-11': ['Theme is a distinctive type face occupying a',
             'special place between the roman and sans-serif',
             'type designs. It is highly contemporary in',
             'appearance having a crispness and clarity much',
             'sought after by today’s designers. It has a',
             'simplicity ideal for book and catalog setting.'],
    'UN-11': ['This example of Univers, a precisely defined',
              'sans-serif face, was created by Adrian Frutiger',
              'for the IBM ‘‘Selectric’’ Composer. Univers is',
              'a versatile face, well suited for advertising and',
              'technical literature. It is effectively used for',
              'direct mail pieces, statistical copy and folders.'],
    'UN-11-C': ['This example of Univers, a crisply defined sans-serif',
                'type face, was created by Adrian Frutiger for the IBM',
                '‘‘Selectric’’ Composer. It has an elegant simplicity,',
                'making for a clean, clear type impression. Univers is',
                'a strong type face, minus typographical eccentricities.',
                'It is a practical face for both sales and technical copy.'],
}

# the specimens: (code, page, the row of the rule under the heading, roughly)
CATALOG = [
    ('AR-8-M', 7, 527), ('AR-8-I', 7, 2560), ('AR-8-B', 7, 4656),
    ('AR-10-M', 8, 512), ('AR-10-I', 8, 2560), ('AR-10-B', 8, 4635),
    ('AR-12-M', 9, 522), ('AR-12-I', 9, 2560), ('AR-12-B', 9, 4647),
    ('BA-8-M', 10, 539), ('BA-8-I', 10, 2588), ('BA-8-B', 10, 4666),
    ('BA-9-M', 11, 510), ('BA-9-I', 11, 2560), ('BA-9-B', 11, 4640),
    ('BA-11-M', 12, 493), ('BA-11-I', 12, 2541), ('BA-11-B', 12, 4622),
    ('B-8-M', 13, 486), ('B-8-I', 13, 2538), ('B-8-B', 13, 4618),
    ('B-10-M', 14, 535), ('B-10-I', 14, 2584), ('B-10-B', 14, 4661),
    ('B-12-M', 15, 520), ('B-12-I', 15, 2569), ('B-12-B', 15, 4647),
    ('C-6-M', 16, 509), ('C-6-I', 16, 2560), ('C-6-B', 16, 4635),
    ('C-8-M', 17, 494), ('C-8-I', 17, 2560), ('C-8-B', 17, 4629),
    ('C-9-M', 18, 511), ('C-9-I', 18, 2560), ('C-9-B', 18, 4636),
    ('C-10-M', 19, 555), ('C-10-I', 19, 2607), ('C-10-B', 19, 4684),
    ('C-11-M', 20, 504), ('C-11-I', 20, 2551), ('C-11-B', 20, 4630),
    ('CN-6-M', 21, 512), ('CN-6-B', 21, 2560), ('CN-8-M', 21, 4637),
    ('CN-8-B', 22, 507), ('CN-10-M', 22, 2555), ('CN-10-B', 22, 4634),
    ('CG-6-M', 23, 520), ('CG-8-M', 23, 2571),
    ('CG-10-M', 24, 547), ('CG-12-M', 24, 2597),
    ('J-8-M', 25, 528), ('J-8-I', 25, 2579), ('J-8-B', 25, 4660),
    ('J-8-BI', 26, 494), ('J-10-M', 26, 2545), ('J-10-I', 26, 4627),
    ('J-10-B', 27, 507), ('J-10-BI', 27, 2559), ('J-11-M', 27, 4641),
    ('J-11-I', 28, 564), ('J-11-B', 28, 2612), ('J-11-BI', 28, 4695),
    ('PR-7-M', 29, 564), ('PR-7-I', 29, 2616), ('PR-8-M', 29, 4695),
    ('PR-8-I', 30, 507), ('PR-8-B', 30, 2551), ('PR-8-BI', 30, 4632),
    ('PR-9-M', 31, 518), ('PR-9-I', 31, 2569), ('PR-9-B', 31, 4647),
    ('PR-9-BI', 32, 512), ('PR-10-M', 32, 2560), ('PR-10-I', 32, 4639),
    ('PR-10-B', 33, 507), ('PR-10-BI', 33, 2560), ('PR-11-M', 33, 4639),
    ('PR-11-I', 34, 543), ('PR-11-B', 34, 2593), ('PR-11-BI', 34, 4640),
    ('P-8-M', 35, 523), ('P-8-I', 35, 2573), ('P-10-M', 35, 4645),
    ('P-10-I', 36, 499), ('P-12-M', 36, 2548), ('P-12-I', 36, 4624),
    ('T-8-M', 37, 538), ('T-8-I', 37, 2588), ('T-8-B', 37, 4661),
    ('T-10-M', 38, 535), ('T-10-I', 38, 2585), ('T-10-B', 38, 4661),
    ('T-11-M', 39, 506), ('T-11-I', 39, 2559), ('T-11-B', 39, 4640),
    ('UN-7-M', 40, 542), ('UN-8-L', 40, 2586), ('UN-8-M', 40, 4666),
    ('UN-8-MI', 41, 533), ('UN-8-B', 41, 2579), ('UN-10-L', 41, 4655),
    ('UN-10-M', 42, 516), ('UN-10-MI', 42, 2562), ('UN-10-B', 42, 4642),
    ('UN-10-MC', 43, 505), ('UN-10-MIC', 43, 2552), ('UN-10-BC', 43, 4632),
    ('UN-11-L', 44, 547), ('UN-11-M', 44, 2594), ('UN-11-MI', 44, 4690),
    ('UN-11-LC', 45, 559), ('UN-11-MC', 45, 2609), ('UN-11-MIC', 45, 4690),
    ('UN-11-B', 46, 539), ('UN-11-BC', 46, 2587),
]
# blocks spoilt in the scan (a piece of another page's proof pasted over them): left out
SPOILT = {('UN-11-MC', '2pt'), ('UN-11-MIC', 'charset'), ('UN-11-MIC', 'solid')}

# the typefaces: {element code: (family, the size its glyphs are traced at)}; their styles: {code: style}
TYPEFACES = {'AR': ('Aldine Roman', 12), 'BA': ('Baskerville', 11), 'B': ('Bodoni Book', 12),
             'C': ('Century', 11), 'CN': ('Classified News', 10), 'CG': ('Copperplate Gothic', 12),
             'J': ('Journal Roman', 11), 'PR': ('Press Roman', 11), 'P': ('Pyramid', 12), 'T': ('Theme', 11),
             'UN': ('Univers', 11), 'UNC': ('Univers Condensed', 11)}
STYLES = {'M': 'Regular', 'I': 'Italic', 'B': 'Bold', 'BI': 'Bold Italic', 'L': 'Light', 'MI': 'Italic'}
# the escapement, units to the inch, of each typeface's elements by point size: mostly 1/96 inch up to 8
# point, 1/84 at 9 and 10, 1/72 at 11 and 12, but Century, Classified News and Copperplate Gothic set their
# larger sizes a step coarser, and Univers Condensed its a step finer (measured: from each size's pairs of
# neighbours, and the unit that makes a face's widths whole numbers)
ESCAPEMENT = {'': {6: 96, 7: 96, 8: 96, 9: 84, 10: 84, 11: 72, 12: 72},
              'C': {6: 96, 8: 84, 9: 84, 10: 72, 11: 72},
              'CN': {6: 96, 8: 84, 10: 72},
              'CG': {6: 96, 8: 84, 10: 72, 12: 72},
              'UNC': {10: 96, 11: 84}}


def escapement(tf, size):
    return ESCAPEMENT.get(tf, ESCAPEMENT[''])[size]


SLANT = 0.21                # how far the italics lean (x per y), for grouping their pieces of ink


def face_name(code):
    """'PR-11-BI' -> ('PR', 'PressRomanBoldItalic'): the typeface and the style's name (the font's file name,
    less 'Composer'); Univers's condensed styles (MC, LC, ...) are a typeface of their own"""
    tf, size, st = code.split('-')
    if tf == 'UN' and st.endswith('C'): tf, st = 'UNC', st[:-1]
    style = STYLES[st]
    return tf, TYPEFACES[tf][0].replace(' ', '') + ('' if style == 'Regular' else style.replace(' ', ''))


def text(code, kind):
    tf, size, st = code.split('-')
    if kind == 'charset': return COPPERPLATE if tf == 'CG' else CHARSET
    return TEXT.get(f'{tf}-{size}' + ('-C' if tf == 'UN' and st.endswith('C') else ''))


def load():
    """{face: (size, slant, blocks)}, and {face: (typeface, family, style)}"""
    p = os.path.join(HERE, 'blocks.json')
    B = json.load(open(p)) if os.path.exists(p) else {}
    faces, info = {}, {}
    for code, page, _ in CATALOG:
        tf, face = face_name(code)
        st = code.split('-')[2]
        size = int(code.split('-')[1])
        family = TYPEFACES[tf][0]
        style = STYLES[st[:-1] if tf == 'UNC' else st]
        info[face] = (tf, family, style)
        f = faces.setdefault(face, [TYPEFACES[tf][1], SLANT if 'Italic' in style else 0.0, []])
        for kind, box in B.get(code, {}).items():
            lines = text(code, kind)
            if lines is None or (code, kind) in SPOILT: continue
            if kind != 'charset' and size != TYPEFACES[tf][1]: continue      # paragraphs at the main size only
            f[2].append((scan(page), tuple(box), lines, size))
    return {k: tuple(v) for k, v in faces.items()}, info


FACES, INFO = load()
