"""The faces of Stephenson Blake's 1959 specimen book and where each is shown.

Each face: its page's scan, and its lines of type in order down the page, each (size in points, its text).  A
ligature is written as one character (ﬀ ﬁ ﬂ ﬃ ﬄ, and CT for the c-t ligature, which has no Unicode character of its
own); a space is a space in the line, between whose neighbours no spacing is measured.  A size's label
("72 Point"), the running head and the folio are passed over by their height.
"""

CT = '\ue000'          # the c-t ligature (a private-use character; its glyph is named c_t)

FACES = {
    'BaskervilleOldFace': dict(
        page=19, scan='1959StephensonBlake_0022.jp2',
        lines=[(72, 'ABCabc'), (60, 'DEFdefg'), (48, 'GHIJhijklm'), (36, 'KLMNnopqrstu'),
               (30, 'OPQRSTUVWXY'), (30, 'vwxyzæœ ﬀﬂﬃﬄ' + CT),
               (24, 'ABCDEFGHIJKLMNO'), (24, 'PQRSTUVWXYZÆŒ&'), (24, 'abcdefghijklmnopqrstuvwxy'),
               (24, 'zæœﬁﬀﬂﬃﬄ' + CT), (24, '1234567890£$ ,.:;-!?’(')]),
}
