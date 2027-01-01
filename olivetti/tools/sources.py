"""Where every face's text is on the scans.

A face's block is (scan, (x0, x1, y0, y1), pitch, lines): the box in pixels of the scan around the face's
sample, the face's pitch (10, 12 or 15 characters to the inch) and the text of its lines in order.  In a
text, '·' marks a character that is read but not used.  Spaces don't need to be exact: the reader finds each
word's cells from where its ink is.

The source is Olivetti USA's brochure "Typestyles" (1980s), archive.org olivetti-typestyles, at 600 dpi:
P[n] is the scan of its page n (scans/olivetti-<n>.jp2).  Every printwheel's sample is a sentence naming it,
then its keyboard: the capitals and the shifted signs, the lower case and the figures, and (on most) a line
of the pound sign, the dead accents, ç é ñ Ñ, the bar and the Spanish ¿ ¡.
"""

UC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LC = 'abcdefghijklmnopqrstuvwxyz'

P = {n: f'olivetti-{n:04d}.jp2' for n in range(1, 5)}
RESAMPLE = {}                        # (the scans are 600 dpi already)

FACES = {
    'DistinctivePica': [(P[4], (1400, 5000, 1589, 2093), 10, [
        'This is a sample of Distinctive Pica type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Tiber': [(P[4], (1400, 5000, 2123, 2627), 10, [
        'This is a sample of Tiber type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Orator': [(P[4], (1400, 5000, 2657, 3160), 10, [
        'This is a sample of Orator type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'UniversalPica': [(P[4], (1400, 5000, 3190, 3695), 10, [
        'This is a sample of Universal Pica type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'TiberLegal': [(P[4], (1400, 5000, 3725, 4229), 10, [
        'This is a sample of Tiber Legal type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !¶°$%§&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'EsteemPica': [(P[4], (1400, 5000, 4259, 4761), 10, [
        'This is a sample of Esteem Pica type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Victoria': [(P[4], (1400, 5000, 4791, 5295), 10, [
        'This is a sample of Victoria type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Manifold': [(P[4], (1400, 5000, 5325, 5829), 10, [
        'THIS IS A SAMPLE OF MANIFOLD TYPE FACE.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ  1234567890-=]½;'/.,",
        '£ ¨ ^ Ç É ` ´ Ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Courier10': [(P[4], (1400, 5000, 5859, 6363), 10, [
        'This is a sample of Courier type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'OCRA722': [(P[2], (1500, 5000, 537, 1040), 10, [
        'THIS IS A SAMPLE OF OCR-A 722 TYPE FACE.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  ···$%|&*{}_+··:"?.,',
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ  1234567890-=··;'/.,",
    ], {'ref': 'all'})],
    'OCRA724': [(P[2], (1500, 5000, 1070, 1573), 10, [
        'This is a sample of OCR-A 724 type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  ···$%|&*{}_+··:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=··;'/.,",
    ], {'ref': 'all'})],
    'OCRB': [(P[2], (1500, 5000, 1603, 2106), 10, [
        'This is a sample of OCR-B type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%>&*()|+[¤:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]·;'/.,",
    ], {'ref': 'all'})],
    'CourierLegal10': [(P[2], (1500, 5000, 2669, 3173), 10, [
        'This is an example of Courier 10 Legal type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¶:"?.',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]§;'/.,",
        '® ÷ • ° © · £ ™ † | > <',
    ], {'ref': 'all'})],
    'BookfaceAcademic': [(P[2], (1500, 5000, 3203, 3709), 10, [
        'This is an example of Bookface Academic type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'UniversalElite': [(P[2], (1500, 5000, 3739, 4243), 12, [
        'This is a sample of Universal Elite type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890·=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all', 'one': 'r'})],
    'Linear': [(P[2], (1500, 5000, 4273, 4777), 12, [
        'This is a sample of Linear type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'EsteemElite': [(P[2], (1500, 5000, 4807, 5311), 12, [
        'This is a sample of Esteem Elite type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Roma': [(P[2], (1500, 5000, 5341, 5844), 12, [
        'This is a sample of Roma type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*() +[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all', 'one': '-', 'despeck': 't', 'slant': 0.18, 'cuts': 'Roma', 'cut': 'BCDELMPQ'})],
    'Italico1': [(P[2], (1500, 5000, 5874, 6378), 12, [
        'This is a sample of Italico 1 type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'LetterGothic': [(P[3], (1500, 5000, 537, 1039), 12, [
        'This is a sample of Letter Gothic type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*() +[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all', 'one': '-'})],
    'FinancialGothic': [(P[3], (1500, 5000, 1069, 1571), 12, [
        'This is a sample of Financial Gothic type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Victoria2': [(P[3], (1500, 5000, 1601, 2106), 12, [
        'This is a sample of Victoria 2 type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'Courier12': [(P[3], (1500, 5000, 2136, 2640), 12, [
        'This is a sample of Courier type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all'})],
    'CourierLegal12': [(P[3], (1500, 5000, 2670, 3174), 12, [
        'This is an example of Courier 12 Legal type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¶:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]§;'/.,",
        '® ÷ • ° © · £ ™ † | > <',
    ], {'ref': 'all'})],
    'Mikron': [(P[3], (1500, 5000, 5873, 6376), 15, [
        'This is a sample of Mikron type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*()_+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ], {'ref': 'all', 'despeck': 'T;'})],
}

# Faces whose lower-case keys type small capitals; and whose type capitals with both
SMALL_CAPS = {'Orator'}
CAPS_ONLY = {'Manifold', 'OCRA722'}

# The proportional (PS) printwheels: for tools/avs.py
AVS = {
    'Kent': [(P[3], (1500, 5000, 3739, 4243), 'PS', [
        'This is a sample of Kent type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*() _+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ])],
    'Venezia': [(P[3], (1500, 5000, 4273, 4777), 'PS', [
        'This is a sample of Venezia type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*() _+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½;'/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ])],
    'Italic': [(P[3], (1500, 5000, 4807, 5311), 'PS', [
        'This is a sample of Italic type face.',
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ  !@#$%¢&*() _+[¼:"?.,',
        "abcdefghijklmnopqrstuvwxyz  1234567890-=]½; '/.,",
        '£ ¨ ^ ç é ` ´ ñ Ñ | ¿ ¡',
    ])],
}
