"""Where each face's text is on the scans of IBM's "Selectric Composer Type Style Portfolio".

Each specimen in the portfolio is one size of one style: its character set in three lines, then a paragraph
set three times (solid, 1 point leaded, 2 point leaded). A block is (scan, box, lines): the box is x0, y0, x1,
y1 in pixels of the scan, and the lines are what its lines of type say, top to bottom.
"""

def scan(page):
    return f'composer-portfolio-{page:04d}.jp2'

# the character set of the Press Roman specimens, in three lines
CHARSET = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ',
           'abcdefghijklmnopqrstuvwxyz',
           '1234567890$.,-‘’:;!?*½¼¾–()[]=†/+%&@']

# the 11-point Press Roman paragraph, as each of its specimens breaks it
PR11 = ['Press Roman is a practical type face featuring',
        'excellent form and clarity. Characteristically,',
        'Press Roman has no pronounced thick or thin',
        'lines as found frequently in other type faces.',
        'It is a sturdily constructed face, rich in feeling,',
        'that can be employed for numerous purposes.']

# {style: (point size, slant, blocks)}; slant is how far the type leans (x per y), for grouping its pieces. A
# block is (scan, box, lines) or (scan, box, lines, size) for one at another size than the face's: those give
# more samples of the widths (in units, the same at every size), not glyphs
FACES = {
    'PressRoman': (11, 0.0, [
        (scan(33), (540, 4700, 2360, 5020), CHARSET),
        (scan(33), (540, 5600, 2360, 6180), PR11),          # solid
        (scan(33), (2520, 4700, 4360, 5320), PR11),         # 1 point leaded
        (scan(33), (2520, 5500, 4360, 6170), PR11),         # 2 point leaded
    ]),
    'PressRomanItalic': (11, 0.21, [
        (scan(34), (740, 600, 2560, 900), CHARSET),
        (scan(34), (740, 1480, 2560, 2060), PR11),
        (scan(34), (2700, 600, 4540, 1200), PR11),
        (scan(34), (2700, 1400, 4540, 2040), PR11),
    ]),
    'PressRomanBold': (11, 0.0, [
        (scan(34), (740, 2660, 2560, 2960), CHARSET),
        (scan(34), (740, 3540, 2560, 4100), PR11),
        (scan(34), (2700, 2640, 4540, 3260), PR11),
        (scan(34), (2700, 3460, 4540, 4100), PR11),
    ]),
    'PressRomanBoldItalic': (11, 0.21, [
        (scan(34), (740, 4740, 2560, 5040), CHARSET),
        (scan(34), (740, 5620, 2580, 6180), PR11),
        (scan(34), (2700, 4720, 4540, 5340), PR11),
        (scan(34), (2700, 5540, 4540, 6180), PR11),
    ]),
}


def charset(page, top, size):
    """a smaller specimen's character set: between the rule under its heading (at row top) and the next rule,
    in the page's left column (from x 580 on odd pages, 760 on even)"""
    left = 580 if page % 2 else 760
    return (scan(page), (left - 20, top + 12, left + 1840, top + 425), CHARSET, size)


# Press Roman's other specimens, each page's three: (page, rule under the heading, size, style)
for page, top, size, style in [
        (29, 564, 7, ''), (29, 2616, 7, 'Italic'), (29, 4695, 8, ''),
        (30, 507, 8, 'Italic'), (30, 2552, 8, 'Bold'), (30, 4632, 8, 'BoldItalic'),
        (31, 518, 9, ''), (31, 2569, 9, 'Italic'), (31, 4648, 9, 'Bold'),
        (32, 512, 9, 'BoldItalic'), (32, 2560, 10, ''), (32, 4639, 10, 'Italic'),
        (33, 507, 10, 'Bold'), (33, 2560, 10, 'BoldItalic')]:
    FACES['PressRoman' + style][2].append(charset(page, top, size))
