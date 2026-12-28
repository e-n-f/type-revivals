"""Where every face's lines are on the scans.

A line is (scan, (x0, y0, x1, y1), text): the box in pixels of the scan, and what the line says.  Spaces in the
text are word spaces; every other character is one group of ink (or, for those in MULTI, several side by side).
"""

# IBM, "IBM type styles: single element / print wheel" (about 1980), page 7, "Proportional spacing type styles":
# for each face a paragraph, the alphabets and two lines of signs, typed on the Electronic Typewriter 50 in
# 1/60-inch units.  1183 dpi, printed at the typewriter's size (its 10-pitch Courier is 118.3 px to the character).
WHEEL = 'print-wheel-07.jp2'
WHEEL_DPI = 1182.6
# IBM, "IBM Typewriter Catalog: IBM Selectric System/2000 Typewriters" (1980s), pages 24, 26, 28 and 30: each
# face's alphabets with the signs of its top row.  1200 dpi.
S24, S26, S28, S30 = (f'system-2000-{p}.jp2' for p in (24, 26, 28, 30))

PARA = ['The IBM Electronic Typewriter 50 offers the distinctive appearance',
        'of proportional spacing...which gives each character its proper',
        'space for a high-quality appearance.']
UC, LC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'
SIGNS = ['°!@#$%¢&*()_+¼[:"?', "±1234567890-=½];'/,."]
# Essay Italic's element has the Latin American keyboard
SIGNS_LA = ['Ñ!°#$%/&*()_+¼[:"?', "ñ1234567890-=½];'¿,."]
MULTI = {'"': 2}

# the first and last rows of each of the page's five lines (paragraph, alphabets beside the signs)
WHEEL_ROWS = {
    'Arcadia':        [(838, 1000), (1065, 1227), (1292, 1453), (1513, 1673), (1741, 1902)],
    'Boldface':       [(2187, 2363), (2415, 2595), (2646, 2819), (2870, 3030), (3101, 3273)],
    'BoldfaceItalic': [(3554, 3725), (3778, 3953), (4002, 4177), (4226, 4381), (4448, 4620)],
    'EssayItalic':    [(4908, 5082), (5134, 5307), (5358, 5532), (5583, 5737), (5808, 5983)],
    'Modern':         [(6261, 6432), (6491, 6661), (6719, 6886), (6940, 7086), (7169, 7334)],
    'Thesis':         [(7608, 7779), (7831, 8006), (8059, 8231), (8287, 8446), (8510, 8681)],
    'Title':          [(8969, 9141), (9191, 9370), (9421, 9591), (9644, 9796), (9875, 10046)],
}
PAD = 25
SPLIT_X = 6700          # the alphabets end, and the signs begin, left of this column


def wheel(face):
    rows = WHEEL_ROWS[face]; signs = SIGNS_LA if face == 'EssayItalic' else SIGNS
    out = [(WHEEL, (2950, a - PAD, 10100, b + PAD), t) for (a, b), t in zip(rows[:3], PARA)]
    for (a, b), alpha, sg in zip(rows[3:], (UC, LC), signs):
        out.append((WHEEL, (2950, a - PAD, SPLIT_X, b + PAD), alpha))
        out.append((WHEEL, (SPLIT_X, a - PAD, 10100, b + PAD), sg))
    return out


# the catalogue's two lines: the upper-case alphabet and the top row's shifted signs, then the lower case and
# the top row (its signs are not always all there: they are matched to the alphabets' places, not counted)
S2000_UC = UC + '°!@#$%¢&*()_+'
S2000_LC = LC + '±1234567890-='
S2000_ROWS = {
    'Arcadia':        [(S24, 3195, 3364), (S24, 3406, 3575)],
    'Boldface':       [(S24, 7394, 7561), (S24, 7628, 7799)],
    'BoldfaceItalic': [(S24, 8602, 8762), (S24, 8835, 9011)],
    'Essay':          [(S26, 7091, 7256), (S26, 7315, 7489)],
    'EssayItalic':    [(S26, 7985, 8153), (S26, 8205, 8385)],
    'Modern':         [(S28, 4404, 4559), (S28, 4630, 4803),
                       (S28, 5010, 5164), (S28, 5210, 5381)],    # and Modern Accounting's, the same letters
    'Thesis':         [(S30, 9870, 10031), (S30, 10088, 10263)],
    'Title':          [(S30, 10466, 10625), (S30, 10679, 10858)],
}


def s2000(face):
    rows = S2000_ROWS[face]
    return [(scan, (2000, a - PAD, 7400, b + PAD), S2000_UC if i % 2 == 0 else S2000_LC)
            for i, (scan, a, b) in enumerate(rows)]


FACES = ['Arcadia', 'Boldface', 'BoldfaceItalic', 'Essay', 'EssayItalic', 'Modern', 'Thesis', 'Title']
ITALIC = {'BoldfaceItalic': 12.0, 'EssayItalic': 12.0}        # slant of the italics, degrees (refitted in read.py)
# a face without a page of its own takes its first guess at the widths from its italic
WIDTHS_LIKE = {'Essay': 'EssayItalic'}


def lines(face):
    return (wheel(face) if face in WHEEL_ROWS else []) + s2000(face)
