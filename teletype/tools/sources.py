"""The source lines for the Teletype revival: what each line of each scan says, and where it is.

The source is John G. Kemeny and Thomas E. Kurtz's *BASIC Programming*, whose listings and runs are the
Teletype's own printouts, reproduced photographically: Dartmouth's time-sharing terminals were Teletype Model
33s and 35s, which print a single fixed-pitch face of capitals, digits and signs, 10 characters to the inch and
6 lines to the inch. The scans are screenshots of the book's pages at various sizes; the reader resamples each
so that the characters are 60 px apart, as in the other revivals' 600-dpi scans. Each line is transcribed as
printed, with its spacing (a listing's statements start in the sixth column, or the fifth); a character
written X is not read (one printed over its neighbour, or crossed by a pen stroke).
"""

X = '◊'
UC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LC = 'abcdefghijklmnopqrstuvwxyz'
SMALL_CAPS = set(); CAPS_ONLY = {'Teletype'}
WORD_PHASE = False          # no half spaces: every character on the line's own grid

def P(n): return f'basic-{n:02d}.png'

# each screenshot's pitch, in its own pixels, as the reader finds it: resampled to 60 px
PITCH = {1: 45.7, 2: 44.8, 3: 44.6, 4: 42.15, 5: 44.55, 6: 37.95, 7: 45.35, 8: 45.5, 9: 45.3, 10: 42.75,
         11: 43.05, 12: 45.95, 13: 40.45}
RESAMPLE = {P(n): 60 / p for n, p in PITCH.items()}

def L(num, stmt='', col=5):
    """a listing's line: its number, and its statement starting in column col"""
    return (num.ljust(col) + stmt) if stmt else num

def cols(*parts):
    """a line of columns: (column, text) pairs"""
    s = ''
    for c, t in parts: s = s.ljust(c) + t
    return s

def block(n, box, texts, **opts):
    return (P(n), box, 10, texts, dict(ref='all', **opts))

TELETYPE = [
    # INTEGR (a listing)
    block(1, (0, 2170, 0, 1728), [
        'INTEGR    08/07/69  20:57',
        L('10', 'DEF FNF(X) = X↑2 + 3*X + 1'), L('20', 'READ A, B, E'),
        L('30', 'PRINT "TRAPEZOID", "MIDPOINT", "SIMPSON"'), L('40', 'LET H = B - A'),
        L('50', 'LET T = (FNF(A) + FNF(B))*H'), L('60', 'LET M = 0'), L('70'),
        L('100', 'LET T = (T+M)/2'), L('120', 'LET M = 0'), L('130', 'FOR X = A+H/2 TO B STEP H'),
        L('140', '   LET M = M + FNF(X)'), L('150', 'NEXT X'), L('160', 'LET M = M*H'),
        L('170', 'LET S = (T + 2*M)/3'), L('180', 'PRINT T, M, S'), L('185', 'LET H = H/2'),
        L('190', 'IF ABS(T-M)/ABS(S) > E THEN 100'), L('195'), L('900', 'DATA  1, 5'), L('910', 'DATA  1E-6')]),
    # ECHAIN
    block(2, (0, 1992, 0, 1676), [
        'ECHAIN    03 FEB 71  17:42',
        L('100', 'DIM  P(20,20), M(20,20), Z(20,20)'), L('105', 'DIM  A(1,20), B(1,20)'), L('110'),
        L('120', 'READ N'), L('130', 'MAT READ P(N,N)'), L('140', 'MAT Z = IDN(N,N)'), L('150'),
        L('160', 'PRINT "TRANSITION PROBABILITIES"'), L('170', 'MAT PRINT P'), L('180', 'PRINT'), L('190'),
        L('200', 'MAT Z = Z - P'), L('210', 'FOR I = 1 TO N'), L('220', '   LET Z(I,N) = 1'), L('230', 'NEXT I'),
        L('240', 'MAT M = INV(Z)'), L('245', 'MAT A = ZER(1,N)'), L('250', 'FOR J = 1 TO N'),
        L('260', '   LET A(1,J) = M(N,J)'), L('270', 'NEXT J')]),
    # ECHAIN, continued (below a line cut off at the top)
    block(3, (0, 2170, 18, 1722), [
        L('370', '   NEXT J'), L('380', 'NEXT I'), L('390', 'MAT Z = INV(M)'), L('400'),
        L('410', 'FOR I = 1 TO N'), L('420', '   FOR J = 1 TO N'),
        L('430', '      LET M(I,J) = (Z(J,J)-Z(I,J))/A(1,J)'), L('440', '   NEXT J'), L('450', 'NEXT I'),
        L('460', 'PRINT "MEAN FIRST PASSAGE TIMES"'), L('470', 'MAT PRINT M'), L('480', 'PRINT'), L('490'),
        L('500', 'MAT B = A*M'), L('510', 'PRINT "FIRST PASSAGE TIMES IN EQUILIBRIUM"'), L('530', 'MAT PRINT B'),
        L('540'), L('550', 'DATA  3'), L('560', 'DATA  .5, .25, .25'), L('570', 'DATA  .5, 0, .5'),
        L('580', 'DATA  .25, .25, .5'), L('999', 'END'), 'READY']),
    # LINREG (a run, in columns; its X's 31.6228 crossed by a pen stroke)
    block(4, (0, 2308, 0, 1710), [
        'LINREG    07 SEP 70  14:56',
        'NUMBER = 5',
        cols((0, 'MEAN OF X = 520'), (29, 'OF Y = 69.6')),
        cols((0, 'SLOPE = 0.31'), (29, 'Y-INTERCEPT =-91.6002')),
        cols((0, 'SUM-OF-SQUARES TOTAL'), (30, '24706')),
        cols((15, 'MEAN'), (30, '24220.8')), cols((15, 'SLOPE'), (30, '384.401')),
        cols((15, 'RESIDUAL'), (30, '100.799')),
        'STANDARD DEVIATIONS',
        cols((16, 'X'), (30, f'{X}{X}.6228')), cols((16, 'Y'), (30, '11.0136')),
        cols((15, 'ERROR'), (30, '5.79653')), cols((15, 'Y-BAR'), (30, '2.59229')),
        cols((15, 'SLOPE'), (30, '9.16512 E-2')), cols((15, 'Y-INTER.'), (30, '47.7291')),
        'F-RATIO FOR SLOPE = 11.4406', 'CORRELATION COEFFICIENT = 0.890085', 'TIME: 0.195 SEC.', 'READY']),
    # a statistics listing
    block(5, (0, 1988, 0, 1724), [
        L('140', 'READ X'), L('150', 'IF X = 999999 THEN 205'), L('160', 'LET N = N + 1'),
        L('170', 'LET S = S + X'), L('180', 'LET S2 = S2 + X*X'), L('190', 'GO TO 140'), L('200'),
        L('205', 'IF N = 0 THEN 999'), L('210', 'LET M = S/N'), L('220', 'LET V = (N*S2 - S*S)/N/(N-1)'),
        L('230', 'LET D = SQR(V)'), L('240', 'LET P = .6745*D'), L('250', 'LET E = SQR(V/N)'),
        L('260', 'LET C = D/M'), L('270'), L('280', 'PRINT "NUMBER", "SUM", "SUM-SQUARES"'),
        L('285', 'PRINT N, S, S2'), L('290', 'PRINT'), L('295', 'PRINT "MEAN", "VARIANCE", "STD. DEV."'),
        L('300', 'PRINT M, V, D'), L('305', 'PRINT'), L('310', 'PRINT "PROB. ERR.", "STD. DEV. MN.",'),
        L('312', 'PRINT "COEFF. VAR."')]),
    # CODE (two runs; the C and O of its name printed over each other)
    block(6, (0, 2278, 0, 1766), [
        'RUN', f'{X}{X}DE      11 JUN 70  12:52',
        'MESSAGE? GREETINGS FROM THE DARTMOUTH TIMESHARING SYSTEM', 'KEY WORD? MAGIC',
        'ENCODE OR DECODE? ENCODE', 'TRANSLATED MESSAGE:',
        'TSLNWVONACSSVVCFILIGNS VRGUOIWVNLAKNSPWJMTEAWRN', 'TIME: 0.195 SEC.', 'READY',
        'RUN', f'{X}{X}DE      11 JUN 70  12:54',
        'MESSAGE? GREETINGS FROM THE DARTMOUTH TIMESHARING SYSTEM', 'KEY WORD? HOUSE',
        'ENCODE OR DECODE? ENCODE', 'TRANSLATED MESSAGE:',
        'OFZXYQBAKENFIEEAWZSIIFNETBHBSYQAZKMIFCFLHGSKYMA', 'TIME: 0.197 SEC.', 'READY']),
    # a sort and index
    block(7, (0, 1648, 0, 1745), [
        L('300', 'REM   ***SORT***'), L('310', 'LET N0 = N0-1'), L('320', 'FOR I = 1 TO N0'),
        L('325', '   FOR J = 1 TO N0-I'), L('330', '      LET X$ = L$(J)'), L('335', '      LET Y$ = L$(J+1)'),
        L('340', '      IF X$ <= Y$ THEN 380'), L('345', '      LET L$(J) = Y$'),
        L('350', '      LET L$(J+1) = X$'), L('355', '      LET N1 = N(J)'),
        L('360', '      LET N(J) = N(J+1)'), L('370', '      LET N(J+1) = N1'), L('380', '   NEXT J'),
        L('390', 'NEXT I'), L('395'), L('400', 'REM   ***PRINT INDEX***'), L('410', 'LET W$ = "ZZZ"'),
        L('415', 'FOR I = 1 TO N0'), L('420', '   IF W$ = L$(I) THEN 450'), L('425', '   PRINT'),
        L('430', '   LET W$ = L$(I)'), L('435', '   PRINT W$;'), L('440', '   LET C = 0')]),
    # LOCATE
    block(8, (0, 1546, 0, 1540), [
        'LOCATE    08/07/69  15:13',
        L('5', 'DIM A(100), W(30)'), L('10', 'FILES *'), L('20', 'PRINT "NAME OF FILE";'), L('30', 'INPUT N$'),
        L('35', 'PRINT'), L('40', 'FILE #1: N$'), L('50'), L('100', 'PRINT "WORD TO LOCATE";'),
        L('110', 'INPUT Z$'), L('120', 'PRINT'), L('199'), L('200', 'IF END #1 THEN 700'),
        L('210', 'LINPUT #1: A$'), L('220', 'CHANGE A$ TO A'), L('230', 'LET A7 = 1'), L('240', 'LET A9 = A(0)'),
        L('250'), L('300', 'REM  MAIN LOOP')]),
    # an address file's run
    block(9, (0, 1390, 0, 1714), [
        'NAME? WHEELOCK, ELEAZER', 'WHEELOCK, ELEAZER', "MOOR'S CHARITY SCHOOL", 'LEBANON, CONN.',
        'CHANGE ADDRESS? YES', 'ADDRESS? DARTMOUTH COLLEGE', 'TOWN? HANOVER, N. H.', 'MORE? YES',
        'NAME? JONES, JOHN', 'JONES, JOHN', '417 REEVES ROAD', 'LINCOLN, NEBRASKA', 'CHANGE ADDRESS? NO',
        'MORE? YES', 'NAME? SMITH, JOHN', 'NAME NOT FOUND.']),
    # a sales file (its long lines cut off at the right)
    block(10, (0, 1752, 0, 1580), [
        L('100', 'FILES  SALEDATA%: PRICES%'), L('105', 'DIM P(15)'), L('110', 'FOR I = 1 TO 15'),
        L('120', '   READ #2: P(I)'), L('130', 'NEXT I'), L('140'), L('150', 'PRINT "TYPE SALESMAN, ITEM, NUMBER'),
        L('160', 'INPUT S, I, N'), L('170', 'IF S = 0 THEN 999'), L('180', 'LET P = (S-1)*16 + (I-1)'),
        L('190', 'IF P < LOF(1) THEN 300'), L('200', 'PRINT "NON-EXISTENT SALESMAN OR IT'),
        L('210', 'GO TO 150'), L('220'), L('300', 'RESET #1: P'), L('310', 'READ #1: T'),
        L('320', 'LET T = T + N'), L('330', 'RESET #1: P'), L('340', 'WRITE #1: T'), L('350'),
        L('360', 'RESET #1: 16*S - 1'), L('370', 'READ #1: D')]),
    # a critical path
    block(11, (0, 1626, 0, 1524), [
        L('300', 'REM  EARLY TIMES'), L('310', 'FOR I = 1 TO T9'), L('320', '   LET E = 0'),
        L('330', '   FOR J = 1 TO T9'), L('340', '      IF P(I,J) = 0 THEN 390'),
        L('350', '      IF E >= T(J,2) THEN 390'), L('360', '      LET E = T(J,2)'), L('390', '   NEXT J'),
        L('400', '   LET T(I,1) = E'), L('410', '   LET T(I,2) = E + T(I,0)'), L('420', 'NEXT I'), L('430'),
        L('500', 'REM  LATE TIMES'), L('505', 'LET T = T(T9,1)'), L('510', 'FOR I = T9 TO 1 STEP -1'),
        L('520', '   LET E = T'), L('530', '   FOR J = 1 TO T9'), L('540', '      IF P(J,I) = 0 THEN 590'),
        L('550', '      IF E <= T(J,3) THEN 590'), L('560', '      LET E = T(J,3)'), L('590', '   NEXT J')]),
    # a game tree
    block(12, (0, 1780, 0, 1546), [
        L('100', 'PRINT "SELECTED ACTS: ";'), L('105', 'FOR I = I-1 TO 0 STEP -1'),
        L('110', '   LET K = T(I,0)'), L('120', '   IF K > 0 THEN 200'), L('130', '   IF K < 0 THEN 300'),
        L('140', '   LET V(I) = T(I,1)'), L('150', '   GO TO 399'), L('160'), L('200', '   LET S = 0'),
        L('210', '   FOR J = 2 TO 2*K STEP 2'), L('220', '      LET B = T(I,J)'),
        L('230', '      LET S = S + T(I,J-1)*V(B)'), L('240', '   NEXT J'), L('250', '   LET V(I) = S'),
        L('260', '   GO TO 399'), L('270'), L('300', '   LET M = -99999999'),
        L('310', '   FOR J = 2 TO 2*ABS(K) STEP 2'), L('320', '      LET V = V(T(I,J))'),
        L('330', '      IF V <= M THEN 360')]),
    # QUAD (its listing's statements in the fifth column; its long remark cut off at the right)
    block(13, (0, 1878, 0, 1388), [
        'QUAD      31 AUG 70  16:03',
        cols((0, '010'), (7, 'REMARK  ***  THIS IS AN INCORRECT PRO')),
        L('100', 'READ A, B, C', 4), L('110', 'LET D = B↑2- 4*A*C', 4), L('120', 'IF D < 0 THEN 190', 4),
        L('130', 'LET E = SQR(D)', 4), L('140', 'LET F = 2*A', 4), L('150', 'LET R1 = (-B - E)/F', 4),
        L('160', 'LET R2 = (-B + E)/F', 4), L('170', 'PRINT "REAL", R1, R2', 4), L('180', 'GO TO 100', 4),
        L('185'), L('190', 'LET R = -B/F', 4), L('200', 'LET I = SQR(-D)/F', 4),
        L('210', 'PRINT "COMPLEX", R, I', 4), L('220', 'GO TO 100', 4), L('230'),
        L('300', 'DATA  1, -2, 0', 4), L('310', 'DATA  1, -2, 1', 4)]),
]

FACES = {'Teletype': TELETYPE}
