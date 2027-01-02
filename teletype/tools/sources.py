"""The source lines for the Teletype revivals: what each line of each scan says, and where it is.

The scans show two type designs (see README.md): *BASIC Programming* and Bemer's memo are in Murray, the Model 28
and 35 typebox's; all the others are in the Model 33 typewheel's.

Teletype's source is John G. Kemeny and Thomas E. Kurtz's *BASIC Programming*, whose listings and runs are the
Teletype's own printouts, reproduced photographically: Dartmouth's time-sharing terminals were Teletype Model
33s and 35s, which each print a single fixed-pitch face of capitals, digits and signs, 10 characters to the inch
and 6 lines to the inch; the book's listings have the 35's letters. The scans are screenshots of the book's pages at various sizes; the reader resamples each
so that the characters are 60 px apart, as in the other revivals' 600-dpi scans. Each line is transcribed as
printed, with its spacing (a listing's statements start in the sixth column, or the fifth); a character
written X is not read (one printed over its neighbour, or crossed by a pen stroke).
"""

X = '◊'
UC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LC = 'abcdefghijklmnopqrstuvwxyz'
SMALL_CAPS = set(); CAPS_ONLY = {'Teletype', 'TeletypeFreshRibbon', 'TeletypeLight'}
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

# The newsletters' pages: People's Computer Company (1972-74) printed its programs' listings and runs from its
# Teletypes' printouts, and Dr. Dobb's Journal (1976) its readers'.  Each scan is a crop of its page; the boxes
# are written in the page's own pixels, and its offset in the page taken off.
PAGES = {}      # scan: (its x and y in the page, its characters' pitch in its pixels)

def page(scan, off, pitch, blocks):
    PAGES[scan] = (off, pitch); RESAMPLE[scan] = 60 / pitch
    (ox, oy) = off
    return [(scan, (x0 - ox, x1 - ox, y0 - oy, y1 - oy), 10, texts, dict(ref='all', **opts))
            for (x0, x1, y0, y1), texts, *rest in blocks for opts in [rest[0] if rest else {}]]

# PCC vol. 1 no. 1 (October 1972), pages 7 and 8: page coordinates (x0, x1, y0, y1)
HOW_RND = 'HOW MANY RANDOM NUMBERS?'
PCC_1972_10_P7 = [
    ((3100, 5450, 1360, 2570), ['100 REMARK RANDOM NUMBERS', '105 RANDOM', '110 PRINT "HOW MANY RANDOM NUMBERS";',
        '120 INPUT N', '130 PRINT', '140 FOR K=1 TO N', '150 PRINT RND(0)', '160 NEXT K', '170 PRINT',
        '180 GO TO 110', '999 END', 'RUN']),
    ((3100, 4745, 2660, 4460), [HOW_RND + '10', '.9933801', '.3014295', '.8681556', '.4960684', '.1630098', '.5134436',
        '.6135728', '.06044509', '.840515', '.499084', HOW_RND + '3', '.4298691', '.08745875', '.6559309']),
    ((3100, 4610, 4560, 4670), [HOW_RND]),
    ((3100, 4500, 5030, 5150), ['150 PRINT 10*RND(0)']),
    ((3100, 4650, 5440, 7250), ['RUN', HOW_RND + '12', '9.934811', '5.302479', '2.401577', '6.687152', '8.508723',
        '.8679659', '8.629288', '3.964037', '6.120626', '1.047425', '1.198915', '7.766666', HOW_RND]),
    ((3100, 4700, 7650, 7760), ['150 PRINT INT(10*RND(0))']),
    ((3100, 5300, 8050, 8420), ['RUN', HOW_RND + '13']),     # (its single digits, below, too small to find as lines)
    ((3100, 5300, 9840, 9990), [HOW_RND]),
]
WHAT = 'WHAT IS YOUR GUESS?'; SMALL = 'TOO SMALL. TRY A LARGER NUMBER.'
PCC_1972_10_P8 = [
    ((1680, 5500, 1960, 3300), ['100 REM *** NUMBER - A NUMBER GUESSING GAME', '110 RANDOM',
        '200 REM *** PRINT INSTRUCTIONS ON HOW TO PLAY',
        '210 PRINT "I WILL THINK OF A WHOLE NUMBER BETWEEN 1 AND 100."',
        '220 PRINT "TRY TO GUESS MY NUMBER. AFTER EACH GUESS, I WILL"',
        '230 PRINT "TELL YOU IF YOU HAVE GUESSED MY NUMBER OR IF YOUR"', '240 PRINT "GUESS IS TOO SMALL OR TOO BIG."',
        "300 REM *** COMPUTER 'THINKS' OF A NUMBER - CALL IT X", '310 LET X=INT(100*RND(0))+1', '320 PRINT',
        '330 PRINT "OK, I HAVE A NUMBER. START GUESSING."']),
    ((1680, 4380, 3340, 4360), ['400 REM *** HUMAN STARTS GUESSING', '410 PRINT', '420 PRINT "WHAT IS YOUR GUESS";',
        '430 INPUT G', '440 IF G=X THEN 500', '450 IF G>X THEN 480', '460 PRINT "TOO SMALL. TRY A LARGER NUMBER."',
        '470 GO TO 410', '480 PRINT "TOO BIG. TRY A SMALLER NUMBER."', '490 GO TO 410']),
    ((1680, 5000, 4420, 5330), ["500 REM *** HUMAN HAS GUESSED THE COMPUTER'S NUMBER", '510 PRINT',
        '520 PRINT "YOU GOT IT! LET\'S PLAY AGAIN.', '530 PRINT', '540 GO TO 300', '999 END', 'RUN']),
    ((1680, 4800, 5330, 5810), ['I WILL THINK OF A WHOLE NUMBER BETWEEN 1 AND 100.',
        'TRY TO GUESS MY NUMBER. AFTER EACH GUESS, I WILL', 'TELL YOU IF YOU HAVE GUESSED MY NUMBER OR IF YOUR',
        'GUESS IS TOO SMALL OR TOO BIG.']),
    ((1680, 4150, 5880, 8460), ['OK, I HAVE A NUMBER. START GUESSING.'] +
        [t for g in (10, 20, 30, 40, 50, 60, 70) for t in (f'{WHAT} {g}', SMALL)] +
        [f'{WHAT} 80', 'TOO BIG. TRY A SMALLER NUMBER.']),
    ((1680, 3700, 8460, 9440), [f'{WHAT} 71', SMALL, f'{WHAT} 72', SMALL, f'{WHAT} 73',
        'YOU GOT IT! LET\'S PLAY AGAIN."']),
    ((1680, 4600, 9560, 9760), ['OK, I HAVE A NUMBER. START GUESSING.']),
    ((1680, 2950, 9790, 9960), [WHAT]),
]

# PCC vol. 1 no. 5 (May 1973), page 5: REVERSE
HOW_REV = 'HOW MANY SHALL I REVERSE?'
def D(s): return '  '.join(s)          # a list as the run prints it: each number in three columns
PCC_1973_05_P5 = [
    # the run (below its RUN, too close to be told from the line under it), between the notes written over the page
    ((4250, 6200, 1365, 1890), ['DO YOU WANT THE RULES (1=YES  0=NO)? 0', 'HERE WE GO ... THE LIST IS:',
        D('397581462'), HOW_REV + ' 6']),
    ((4310, 5560, 1960, 2200), [D('185793462'), HOW_REV + ' 9']),
    ((4250, 5490, 2270, 2700), [D('264397581'), HOW_REV, D('934627581')]),
    ((4250, 5560, 2740, 3120), [HOW_REV + ' 7', D('572643981'), HOW_REV + ' 3']),
    ((4250, 5480, 3190, 3420), [D('275643981'), HOW_REV]),
    # the listing
    ((300, 2850, 4050, 4590), ['100 REM *** REVERSE - A GAME OF SKILL',
        "110 REM *** PEOPLE'S COMPUTER COMPANY, MENLO PARK CA", '120 RANDOM', '130 DIM A(20)',
        '140 REM *** N = NUMBER OF NUMBERS (1 THRU N)', '150 LET N=9',
        '160 PRINT "DO YOU WANT THE RULES (1=YES  0=NO)";']),
    ((300, 2400, 4590, 5420), ['170 INPUT A', '180 IF A=0 THEN 210', '190 GOSUB 710',
        '200 REM *** MAKE A RANDOM LIST A(1) TO A(N)', '210 LET A(1)=INT((N-1)*RND(0))+2', '220 FOR K=2 TO N',
        '230 LET A(K)=INT(N*RND(0))+1', '240 FOR J=1 TO K-1', '250 IF A(K)=A(J) THEN 230', '260 NEXT J',
        '270 NEXT K']),
    ((300, 2560, 5420, 6035), ['280 REM *** PRINT ORIGINAL LIST AND START GAME', '290 PRINT',
        '300 PRINT "HERE WE GO ... THE LIST IS:"', '310 LET T=0', '320 GOSUB 610',
        '330 PRINT "HOW MANY SHALL I REVERSE";', '340 INPUT R', '350 IF R=0 THEN 520']),
    ((300, 3500, 6035, 10060), ['360 IF R<=N THEN 390', '370 PRINT "OOPS! TOO MANY - I CAN REVERSE AT MOST";N',
        '380 GO TO 330', '390 LET T=T+1', '400 REM *** REVERSE R NUMBERS AND  PRINT NEW LIST',
        '410 FOR K=1 TO INT(R/2)', '420 LET Z=A(K)', '430 LET A(K)=A(R-K+1)', '440 LET A(R-K+1)=Z', '450 NEXT K',
        '460 GOSUB 610', '470 REM *** CHECK FOR A WIN', '480 FOR K=1 TO N', '490 IF A(K)<>K THEN 330',
        '500 NEXT K', '510 PRINT "YOU WON IN";T;"MOVES!!!"', '520 PRINT', '530 PRINT "AGAIN (1=YES  0=NO)";',
        '540 INPUT A', '550 IF A<>0 THEN 210', '560 STOP', '600 REM *** SUBROUTINE *** PRINT LIST A(1) TO A(N)',
        '610 PRINT', '620 FOR K=1 TO N', '630 PRINT A(K);', '640 NEXT K', '650 PRINT', '660 PRINT', '670 RETURN',
        '700 REM *** SUBROUTINE *** PRINT THE RULES', '710 PRINT',
        '720 PRINT "THIS IS THE GAME OF \'REVERSE\'. TO WIN, ALL YOU HAVE"',
        '730 PRINT "TO DO IS ARRANGE THE LIST OF NUMBERS (1 THROUGH";N;")"',
        '740 PRINT "IN NUMERICAL ORDER FROM LEFT TO RIGHT. TO MOVE, YOU"',
        '750 PRINT "TELL ME HOW MANY NUMBERS (COUNTING FROM THE LEFT) TO"',
        '760 PRINT "REVERSE. FOR EXAMPLE, IF THE CURRENT LIST IS:"', '770 PRINT',
        '780 PRINT " 2 3 4 5 1 6 7 8 9"', '790 PRINT', '800 PRINT "AND YOU REVERSE 4, THE RESULT WILL BE:"',
        '810 PRINT', '820 PRINT " 5 4 3 2 1 6 7 8 9"', '830 PRINT', '840 PRINT "NOW, IF YOU REVERSE 5, YOU WIN!"',
        '850 PRINT', '860 PRINT " 1 2 3 4 5 6 7 8 9"', '870 PRINT',
        '880 PRINT "NO DOUBT YOU WILL LIKE THIS GAME OF SKILL, BUT"',
        '890 PRINT "IF YOU WANT TO QUIT, REVERSE 0 (ZERO)."', '900 PRINT', '910 RETURN', '999 END']),
    # another way of making the list
    ((4230, 6200, 6590, 7580), ['210 FOR I=1 TO N', '215 LET A(I)=I', '220 NEXT I',
        '225 FOR I=1 TO INT(19*RND(0))+19', '230 LET X=INT(N*RND(0))+1', '235 LET Y=INT(N*RND(0))+1',
        '240 LET Z=A(X)', '250 LET A(X)=A(Y)', '260 LET A(Y)=Z', '270 NEXT I']),
]

# PCC vol. 1 no. 4 (March 1973): a Teletype that slashes its O and prints its zero plain
# Some of the newsletters' Teletypes slashed the letter O and printed the digit 0 plain (the BASIC Programming
# ones, and the others', slash the 0): their two are read as Ø and ◯, kept apart from the O and the 0.
APART = {'Ø', '◯'}
def OS(lines): return [s.replace('O', 'Ø').replace('0', '◯') for s in lines]
PCC_1973_03_P2 = [
    ((250, 3050, 1530, 3085), OS(['100 REM *** MUGWUMP - A HIDE AND SEEK GAME',
        "110 REM *** PEOPLE'S COMPUTER COMPANY, MENLO PARK CA", '120 RANDOM',
        f'130 REM *** G=GRID SIZE  N=NUMBER OF GUESSES ALLOWE{X}', '140 LET G=10', '150 LET N=5',
        '160 PRINT "DO YOU WANT THE RULES (1=YES  0=NO)";', '170 INPUT Z', '180 IF Z <> 1 THEN 350',
        '190 REM *** RULES IN LINES 200 THRU 330',
        '200 PRINT "A MUGWUMP IS HIDING IN A";G;"BY";G;"GRID. TRY TO"',
        '210 PRINT "FIND HIM BY GUESSING HIS GRIDPOINT. HOMEBASE IS"',
        '220 PRINT "GRIDPOINT  0,0  AND A GUESS IS A PAIR OF WHOLE"',
        '230 PRINT "NUMBERS (0 TO";G-1;") SEPARATED BY A COMMA. THE FIRST"',
        '240 PRINT "NUMBER IS THE DISTANCE TO THE RIGHT OF HOMEBASE"',
        '250 PRINT "AND THE SECOND NUMBER IS THE DISTANCE ABOVE THE"',
        '260 PRINT "HOMEBASE. FOR EXAMPLE, IF YOU THINK THE MUGWUMP"',
        '270 PRINT "IS HIDING 8 UNITS TO THE RIGHT OF HOMEBASE AND"',
        '280 PRINT "3 UNITS ABOVE HOMEBASE, THEN ENTER  8,3  AS YOUR"',
        '290 PRINT "GUESS AND PRESS THE \'RETURN\' KEY."', '300 PRINT',
        '310 PRINT "YOU GET";N;"GUESSES. AFTER EACH GUESS, I WILL"',
        '320 PRINT "TELL YOU HOW FAR (IN A DIRECT LINE) YOU ARE FROM"', '330 PRINT "THE MUGWUMP. "'])),
    ((250, 2550, 3085, 4835), OS(['340 REM *** HIDE MUGWUMP AT RANDOM GRIDPOINT  A,B', '350 LET A=INT(G*RND(0))',
        '360 LET B=INT(G*RND(0))', '370 PRINT', '380 PRINT "MUGWUMP IS HIDING. YOU GET";N;"GUESSES."',
        '390 REM *** N GUESSES ALLOWED - LINES 400 THRU 560', '400 FOR T=1 TO N', '410 PRINT',
        '420 PRINT "WHAT IS YOUR GUESS";', '430 INPUT X,Y', '440 REM *** IF MUGWUMP NOT FOUND GO TO LINE 500',
        '450 IF X <> A THEN 520', '460 IF Y <> B THEN 520', '470 PRINT "YOU FOUND HIM IN";T;"GUESSES!!!"',
        '480 PRINT "LET\'S PLAY AGAIN."', '490 PRINT', '500 GOTO 350',
        '510 REM *** D=STRAIGHTLINE DISTANCE TO MUGWUMP', f'520 LET D=S{X}R((X-A)↑2+(Y-B)↑2)',
        '530 REM *** THEN WE ROUND D TO ONE DECIMAL PLACE', '540 LET D=INT(10*D)/10',
        '550 PRINT "YOU ARE";D;"UNITS FROM THE MUGWUMP."', '560 NEXT T',
        '570 REM *** MUGWUMP NOT FOUND IN N GUESSES', '580 PRINT', '590 PRINT "SORRY, THAT\'S";N;"TRIES."',
        '600 PRINT "MUGWUMP IS AT GRIDPOINT ";A;",";B'])),
    ((250, 2050, 4835, 5090), OS(['610 PRINT "LET\'S PLAY AGAIN."', '620 PRINT', '630 GOTO 350', '640 END'])),
]
# page 11 (PILOT 73's dialogues, each between the article's paragraphs)
PCC_1973_03_P11 = [
    ((3900, 5750, 2090, 2370), OS(['WHAT IS YOUR NAME', '?FEARLESS FRED', 'HELLO, THERE, FEARLESS FRED'])),
    ((3900, 5300, 2800, 2885), OS(['T:WHAT IS YOUR NAME'])),
    ((3900, 4360, 2900, 2980), OS(['A:$NAME'])),         # (an arrow drawn from it to its note)
    ((3900, 5300, 3000, 3075), OS(['T:HELLO, THERE, $NAME'])),
    ((3895, 6780, 3430, 4220), OS(["T:WHAT'S YOUR NAME", 'A:$NAME', 'T:HOW OLD ARE YOU (IN YEARS)', 'A:$AGE',
        'T:WHERE DO YOU LIVE', 'A:$LIVE', 'T:SO, YOUR NAME IS $NAME, AND YOU LIVE IN $LIVE',
        'T:AND YOU ARE $AGE YEARS OLD.'])),
    ((3895, 6900, 5950, 6740), OS(["WHAT'S YOUR NAME", '?CLEOPATRA', 'HOW OLD ARE YOU (IN YEARS)', '?2500',
        'WHERE DO YOU LIVE', '?EGYPT', 'SO, YOUR NAME IS CLEOPATRA, AND YOU LIVE IN EGYPT',
        'AND YOU ARE 2500 YEARS OLD.'])),
    ((580, 2200, 6380, 6760), OS(['T:THIS IS THE QUESTION', 'T:WHAT IS YOUR BIRTHSIGN', 'A:', "T:THAT'S NICE"])),
    ((580, 2200, 7040, 7260), OS(['THIS IS THE QUESTION', 'WHAT IS YOUR BIRTHSIGN'])),
    ((580, 1400, 7600, 7700), OS(['CAPRICORN'])),
    ((580, 1500, 7990, 8090), OS(["THAT'S NICE"])),
    ((580, 3900, 8930, 9300), OS(['WHEN SHE HEARD THIS, THE WICKED WITCH JUMPED ON HER',
        'BROOMSTICK, AND HEADED AS FAST AS SHE COULD FLY BACK', 'TO HER HOUSE IN THE WOODS.',
        'AND WHAT DO YOU THINK SHE DID WHEN SHE GOT THERE'])),
    # (the children's replies, with arrows drawn to them from a note)
    ((580, 1585, 9320, 9420), OS(['?ATE UP THE KIDS'])),
    ((580, 2112, 9425, 9515), OS(['?NO, SHE JUST CHASED THEM'])),
    ((580, 2040, 9525, 9620), OS(['?0000, THE WICKED WITCH!'])),
    ((580, 4000, 9630, 9730), OS(['WELL, WHEN SHE GOT THERE, THE FIRST THING SHE DID WAS...'])),
]
# page 12 (more of PILOT 73: its programs and their runs, in two columns, each beside a printed border)
DARWIN = 'DO YOU KNOW WHAT DARWIN IS FAMOUS FOR'
FATHER = "WHAT AMERICAN WAS THE 'FATHER OF HIS COUNTRY'"
STOCK = ['WHERE IS THE LARGEST STOCK MARKET LOCATED,', 'NEW YORK, MOSCOW, OR LONDON']
PCC_1973_03_P12 = [
    ((405, 2000, 960, 1745), OS(["*BEGIN T:HERE'S THE START", 'U:*MIDDLE', 'T:THIS IS THE END', 'J:*END',
        '*MIDDLE T:THIS IS THE MIDDLE', 'E:', '*END T:GOODBYE', 'E:'])),
    ((405, 1800, 1840, 2470), OS(['?RUN', "HERE'S THE START", 'THIS IS THE MIDDLE', 'THIS IS THE END', 'GOODBYE'])),
    ((405, 3300, 4500, 4980), OS(['T:' + DARWIN, 'A:', 'M:EVOLUTION,SPECIES,BEAGLE', 'TY:FOUND A MATCH!',
        'TN:NO MATCH'])),
    ((405, 3300, 5120, 5375), OS(['?RUN', DARWIN])),
    ((405, 3300, 6680, 6775), OS([DARWIN])),
    ((405, 1400, 6870, 6950), OS(['NO MATCH'])),       # (below its ?NO, which an arrow is drawn to)
    ((405, 3300, 7350, 7600), OS([DARWIN, '?INVENTED SPESES', 'NO MATCH'])),
    ((405, 3300, 8010, 8100), OS([DARWIN])),
    ((405, 2500, 8110, 8300), OS(['?THEORY OF EVOLUTION', 'FOUND A MATCH!'])),
    ((405, 1500, 8920, 9010), OS(['M:EVOL,SPE,BEAG'])),
    ((405, 3300, 9330, 9515), OS([DARWIN, '?THE SEXUAL REVOLUTION'])),
    ((405, 1500, 9780, 9870), OS(['M:EVOL,SPE,BEAG'])),
    ((3665, 6700, 2290, 2990), OS(['T:' + FATHER, 'A:', 'M:GEO,WASH', 'TY:GOOD FOR YOU, SMARTY.', 'JY:*END',
        "T:SORRY, THAT'S NOT IT", '*END E:'])),
    ((3665, 5500, 3400, 3590), OS(['TY:GOOD FOR YOU, SMARTY.', 'JY:*END'])),
    ((3665, 6600, 4140, 4430), OS([FATHER, '?SAM SPADE', "SORRY, THAT'S NOT IT"])),
    ((3665, 6600, 4810, 5120), OS([FATHER, '?WASHINGTON', 'GOOD FOR YOU, SMARTY.'])),
    ((3665, 5100, 6180, 6270), OS(['AY JN  MN  UY  EN  MY'])),
    ((3665, 6600, 7670, 8880), OS(['T:' + STOCK[0], 'T:' + STOCK[1], 'A:', 'M:NEW,YORK,NY', 'Y:RIGHT ON', 'JY:*END',
        'M:MOS', "Y:SORRY, THE RUSSIANS AREN'T CAPITALISTS (YET)", 'JY:*END', 'MN:LON',
        'Y:SORRY, THE SUN HAS SET ON THE EMPIRE', '*END E:'])),
    ((3665, 6600, 8950, 9540), OS(['?RUN'] + STOCK + ['?MOSCOW', "SORRY, THE RUSSIANS AREN'T CAPITALISTS (YET)"])),
    ((3665, 6000, 9610, 10150), OS(['?RUN'] + STOCK + ['?LONDON', 'SORRY, THE SUN HAS SET ON THE EMPIRE'])),
]
# page 20 (Hurkle's listing: a Teletype that slashes its zeros, as the BASIC Programming one does)
def LN(*lines): return [f'{n}  {s}' for n, s in lines]
PCC_1973_03_P20 = [
    ((520, 3200, 4905, 5175), LN((100, "REM *** HURKLE - PEOPLE'S COMPUTER COMPANY, MENLO PARK, CA"), (110, 'RANDOM'),
        (120, 'REM *** N IS THE NUMBER OF GUESSES ALLOWED'), (130, 'LET N=5'))),
    ((520, 2750, 5175, 5425), LN((140, 'PRINT "DO YOU WANT THE RULES (1=YES  0=NO)";'), (150, 'INPUT Z'),
        (160, 'IF Z <> 1 THEN 490'), (170, 'REM *** HERE ARE THE RULES'))),
    ((520, 3290, 5428, 6588), LN((180, 'PRINT "A HURKLE IS HIDING IN A GRID, LIKE THE ONE BELOW."'), (190, 'PRINT'),
        (200, 'PRINT'), (210, 'PRINT TAB(26);"NORTH"'), (220, 'PRINT'), (230, 'FOR K=9 TO 0 STEP -1'),
        (240, 'IF K <> 4 THEN 270'), (250, 'PRINT TAB(8);"WEST    4";TAB(20);". . . . . . . . . .   EAST"'),
        (260, 'GOTO 280'), (270, 'PRINT TAB(14);K;TAB(20);". . . . . . . . . ."'), (280, 'NEXT K'), (290, 'PRINT'),
        (300, 'PRINT TAB(20)"0 1 2 3 4 5 6 7 8 9"'), (310, 'PRINT'), (320, 'PRINT TAB(26);"SOUTH"'), (330, 'PRINT'),
        (340, 'PRINT "TRY TO GUESS WHERE THE HURKLE IS HIDING. YOU GUESS"'),
        (350, 'PRINT "BY TELLING ME THE GRIDPOINT WHERE YOU THINK THAT"'))),
    ((520, 3300, 6588, 8335), LN((360, 'PRINT "THE HURKLE IS HIDING. HOMEBASE IS POINT  0,0  IN"'),
        (370, 'PRINT "THE SOUTHWEST CORNER. YOUR GUESS SHOULD BE A PAIR"'),
        (380, 'PRINT "OF WHOLE NUMBERS, SEPARATED BY A COMMA. THE FIRST"'),
        (390, 'PRINT "NUMBER TELLS HOW FAR TO THE RIGHT OF HOMEBASE AND"'),
        (400, 'PRINT "THE SECOND NUMBER TELLS HOW FAR ABOVE HOMEBASE YOU"'),
        (410, 'PRINT "THINK THE HURKLE IS HIDING. FOR EXAMPLE, IF YOU "'),
        (420, 'PRINT "THINK THE HURKLE IS 7 TO THE RIGHT AND 5 ABOVE"'),
        (430, 'PRINT "HOMEBASE, YOU ENTER  7,5  AS YOUR GUESS AND THEN"'),
        (440, '''PRINT "PRESS THE 'RETURN' KEY. AFTER EACH GUESS, I WILL"'''),
        (450, 'PRINT "TELL YOU THE APPROXIMATE DIRECTION TO GO FOR YOUR"'),
        (460, 'PRINT "NEXT GUESS. GOOD LUCK!"'), (470, 'PRINT'),
        (480, "REM *** HURKLE 'PICKS' A GRIDPOINT AND HIDES"), (490, 'LET A=INT(10*RND(0))'),
        (500, 'LET B=INT(10*RND(0))'), (510, 'PRINT'),
        (520, 'PRINT "THE HURKLE IS HIDING - YOU GET";N;"GUESSES TO FIND HIM."'), (530, 'PRINT'),
        (540, 'REM *** GET A GUESS AND PRINT INFO FOR PLAYER'), (550, 'FOR K=1 TO N'),
        (560, 'PRINT "WHAT IS YOUR GUESS";'), (570, 'INPUT X,Y'), (580, 'IF ABS(X-A)+ABS(Y-B)=0 THEN 710'),
        (590, 'REM *** GO TO INFO SUBROUTINE'), (600, 'GOSUB 760'), (610, 'PRINT'), (620, 'NEXT K'))),
    ((520, 3300, 8340, 9182), LN((630, 'PRINT'), (640, 'REM *** HURKLE WAS NOT FOUND IN N GUESSES'),
        (650, '''PRINT "SORRY, THAT'S";N;"GUESSES."'''), (660, 'PRINT "THE HURKLE IS AT ";A;",";B'), (670, 'PRINT'),
        (680, '''PRINT "LET'S PLAY AGAIN."'''), (690, 'GOTO 490'), (700, 'REM *** HURKLE HAS BEEN FOUND!'),
        (710, 'PRINT'), (720, 'PRINT "YOU FOUND HIM IN"K;"GUESSES!!!"'), (730, '''PRINT "LET'S PLAY AGAIN."'''),
        (740, 'GOTO 490'), (750, 'REM *** SUBROUTINE: PRINT INFORMATION FOR NEXT GUESS'))),
    # (the rest beside a pasted-in drawing)
    ((520, 1460, 9185, 10090), LN((760, 'PRINT "GO ";'), (770, 'IF Y=B THEN 820'), (780, 'IF Y<B THEN 810'),
        (790, 'PRINT "SOUTH";'), (800, 'GOTO 820'), (810, 'PRINT "NORTH";'), (820, 'IF X=A THEN 870'),
        (830, 'IF X<A THEN 860'), (840, 'PRINT "WEST";'), (850, 'GOTO 870'), (860, 'PRINT "EAST";'), (870, 'PRINT'),
        (880, 'RETURN'), (890, 'END'))),
]

def A(addr, by, label, op, arg, note): return f'{addr:<6}{by:<12}{label:<7}{op} {arg:<8}{note}'.rstrip()
# page 73 (the March 1976 issue's breakpoint routine for the 6502: an O-slashing Teletype)
DDJ_1976_03_P17 = [
    ((330, 2000, 1320, 1400), OS(['BUG PROGRAM LISTING         VERSION 1'])),
    ((330, 2240, 1605, 2745), OS([A(*r) for r in [
        ('0200', '85 07', 'NEG', 'STA', '07', ';SAVE MODIFIED P STATUS'),
        ('0202', 'A9 4E', '', 'LDA', '#$4E', ";LOAD A WITH 'N'"),
        ('0204', '20 C6 72', '', 'JSR', 'WRT', ";TYPE 'N'"),
        ('0207', 'A5 07', '', 'LDA', '07', ';RESTORE MODIFIED P'),
        ('0209', '4C 7F 02', '', 'JMP', 'V', ';RETURN TO PROG. V'),
        ('020C', '85 07', 'OVERFL', 'STA', '07', ';SAVE MODIFIED P'),
        ('020E', 'A9 56', '', 'LDA', '#$56', ";LOAD A WITH 'V'"),
        ('0210', '20 C6 72', '', 'JSR', 'WRT', ";TYPE 'V'"),
        ('0213', 'A5 07', '', 'LDA', '07', ';RESTORE MODIFIED P'),
        ('0215', '4C 82 02', '', 'JMP', 'B', ';RETURN TO PROG. B'),
        ('0218', '85 07', 'BRK', 'STA', '07', ';SAVE MODIFIED P'),
        ('021A', 'A9 42', '', 'LDA', '#$42', ";LOAD A WITH 'B'"),
        ('021C', '20 C6 72', '', 'JSR', 'WRT', ";TYPE 'B'"),
        ('021F', 'A5 07', '', 'LDA', '07', ';RESTORE MODIFIED P'),
        ('0221', '4C 86 02', '', 'JMP', 'D', ';RETURN TO PROGRAM D'),
        ('0224', '85 07', 'DEC', 'STA', '07', ';SAVE MODIFIED P'),
        ('0226', 'A9 44', '', 'LDA', '#$44', ";LOAD A WITH 'D'"),
        ('0228', '20 C6 72', '', 'JSR', 'WRT', f";TYP{X} 'D'"),      # (a speck on its E)
        ('022B', 'A5 07', '', 'LDA', '07', ';RESTORE MODIFIED P'),
        ('022D', f'4{X} 89 02', '', 'JMP', 'I', ';RETURN TO PROGRAM I'),  # (its C broken)
        ('0230', '85 07', 'IRQDIS', 'STA', '07', ';SAVE MODIFIED P'),
        ('0232', 'A9 49', '', 'LDA', '#$49', ";LOAD A WITH 'I'"),
    ]])),
]
# page 74 (its continuation)
def AS(rows): return OS([A(*r) for r in rows])
DDJ_1976_03_P18 = [
    ((300, 2180, 410, 1985), AS([
        ('0234', '20 C6 72', '', 'JSR', 'WRT', ";TYPE 'I'"),
        ('0237', 'A5 07', '', 'LDA', '07', ';RESTORE MODIFIED P'),
        ('0239', '4C 8C 02', '', 'JMP', 'Z', ';RETURN TO PROGRAM Z'),
        ('023C', '85 07', 'ZERO', 'STA', '07', ';SAVE MODIFIED P'),
        ('023E', 'A9 5A', '', 'LDA', '#$5A', ";LOAD A WITH 'Z'"),
        ('0240', '20 C6 72', '', 'JSR', 'WRT', ";TYPE 'Z'"),
        ('0243', 'A5 07', '', 'LDA', '07', ';RESTORE MODIFIED P'),
        ('0245', '4C 8F 02', '', 'JMP', 'C', ';RETURN TO PROGRAM C'),
        ('0248', '85 07', 'CARRY', 'STA', '07', ';SAVE MODIFIED P'),
        ('024A', 'A9 43', '', 'LDA', '#$43', ";LOAD A WITH 'C'"),
        ('024C', '20 C6 72', '', 'JSR', 'WRT', ";TYPE 'C'"),
        ('024F', 'A5 07', '', 'LDA', '07', ';RESTORE MODIFIED P'),
        ('0251', '4C 92 02', '', 'JMP', 'CONT', ';RETURN TO PROGRAM CONT'),
        ('0254', '85 00', '', 'STA', '00', ';SAVE A IN 00'),
        ('0256', '86 01', '', 'STX', '01', ';SAVE X IN 01'),
        ('0258', '84 02', '', 'STY', '02', ';SAVE Y IN 02'),
        ('025A', '68', '', 'PLA', '', ';PULL P OT A'),
        ('025B', '85 03', '', 'STA', '03', ';SAVE P IN 03'),
        ('025D', '68', '', 'PLA', '', ';PULL PCL TO A'),
        ('025E', '85 04', '', 'STA', '04', ';SAVE PCL IN 04'),
        ('0260', '68', '', 'PLA', '', ';PULL PCH TO A'),
        ('0261', '85 05', '', 'STA', '05', ';SAVE PCH IN 05'),
        ('0263', 'BA', '', 'TSX', '', ';MOVE S TO X'),
        ('0264', '86 06', '', 'STA', '06', ';SAVE S IN 06'),
        ('0266', 'D8', '', 'CLD', '', ';NOT DECIMAL MODE'),
        ('0267', '20 8A 72', '', 'JSR', 'CRLF', ';DO A CRLF'),
        ('026A', '20 CF 02', '', 'JSR', 'MODPC', ';CORRECT PCL & PCH'),
        ('026D', 'A5 05', '', 'LDA', '05', ';LOAD A WITH PCH'),
        ('026F', '20 B1 72', '', 'JSR', 'WROB', ';TYPE PCH IN HEX'),
        ('0272', 'A5 04', '', 'LDA', '04', ';LOAD A WITH PCL'),
        ('0274', '20 B1 72', '', 'JSR', 'WROB', ';TYPE PCL IN HEX'),
    ])),
    ((300, 2180, 1985, 2600), AS([
        ('0277', '20 77 73', '', 'JSR', 'SPACE', ';SPACE 1 CHARACTER'),
        ('027A', f'A5 {X}', '', 'LDA', '03', ';LOAD A WITH P'),        # (its first 03 smudged)
        ('027C', '2A', '', 'ROL', 'A', ';ROTATE N FLAG TO CARRY'),
        ('027D', 'B0 81', '', 'BCS', 'NEG', ';BRANCH IF N FLAG SET'),
        ('027F', '2A', 'V', 'ROL', 'A', ';ROTATE V FLAG TO CARRY'),
        ('0280', 'B0 8A', '', 'BCS', 'OVERFL', ';BRANCH IF V FLAG SET'),
        ('0282', '2A', 'B', 'ROL', 'A', ';ROTATE PAST UNUSED BIT'),
        ('0283', '2A', '', 'ROL', 'A', ';ROTATE B FLAG TO CARRY'),
        ('0284', 'B0 92', '', 'BCS', 'BRK', ';BRANCH IF B FLAG SET'),
        ('0286', '2A', 'D', 'ROL', 'A', f';ROTATE D FLAG T{X} CARRY'),  # (a speck on its O)
        ('0287', 'B0 9B', '', 'BCS', 'DEC', ';BRANCH IF D FLAG SET'),
        ('0289', '2A', 'I', 'ROL', 'A', ';ROTATE I FLAG TO CARRY'),
    ])),
]
# page 75 (its end)
DDJ_1976_03_P19 = [
    ((420, 2430, 450, 1975), AS([
        ('028A', 'B0 A4', '', 'BCS', 'IRQDIS', ';BRANCH IF I FLAG SET'),
        ('028C', '2A', 'Z', 'ROL', 'A', ';ROTATE Z FLAG TO CARRY'),
        ('028D', 'B0 AD', '', 'BCS', 'ZERO', ';BRANCH IF Z FLAG SET'),
        ('028F', '2A', 'C', 'ROL', 'A', ';ROTATE C FLAG TO CARRY'),
        ('0290', 'B0 B6', '', 'BCS', X * 5, ';BRANCH IF C FLAG SET'),   # (CARRY pasted in, in another type)
        ('0292', '20 77 73', 'CONT', 'JSR', 'SPACE', ';SPAGE 1 CHARACTER'),
        ('0295', 'A5 00', '', 'LDA', '00', ';GET A'),
        ('0297', '20 B1 72', '', 'JSR', 'WROB', ';TYPE A'),
        ('029A', '20 77 73', '', 'JSR', 'SPACE', ';SPACE 1 CHARACTER'),
        ('029D', 'A5 01', '', 'LDA', '01', ';GET X'),
        ('029F', '20 B1 72', '', 'JSR', 'WROB', ';TYPE X'),
        ('02A2', '20 77 73', '', 'JSR', 'SPACE', ';SPACE 1 CHARACTER'),
        ('02A5', 'A5 02', '', f'{X}DA', '02', ';GET Y'),              # (its L broken)
        ('02A7', '20 B1 72', '', 'JSR', 'WROB', ';TYPE Y'),
        ('02AA', '20 77 73', '', 'JSR', 'SPACE', ';TYPE SPACE'),
        ('02AD', 'A5 06', '', 'LDA', '06', ';GET S'),
        ('02AF', '20 B1 72', '', 'JSR', 'WROB', ';TYPE S'),
        ('02B2', '20 8A 72', '', 'JSR', 'CRLF', ';DO A CRLF'),
        ('02B5', '20 B3 73', '', 'JSR', 'RDHEX', ';READ VALID OPCODE'),
        ('02B8', 'A2 00', '', 'LDX', '#$00', ';PREPARE TO LOAD OPCODE'),
        ('02BA', '81 04', '', 'STA', '(04,X)', ';STORE CORRECT OPCODE'),
        ('02BC', 'A6 06', '', 'LDX', '06', ';GET S'),
        ('02BE', '9A', '', 'TXS', '', ';RESTORE STACK POINTER'),
        ('02BF', 'A5 05', '', 'LDA', '05', ';GET PCH'),
        ('02C1', '48', '', 'PHA', '', ';RESTORE PCH TO STACK'),
        ('02C2', 'A5 04', '', 'LDA', '04', ';GET PCL'),
        ('02C4', '48', '', 'PHA', '', ';RESTORE PCL TO STACK'),
        ('02C5', 'A5 03', '', 'LDA', '03', ';GET P'),
        ('02C7', '48', '', 'PHA', '', ';RESTORE P TO STACK'),
        ('02C8', 'A4 02', '', 'LDY', '02', ';RESTORE Y'),
    ])),
    ((420, 2430, 1978, 2690), AS([
        ('02CA', 'A6 01', '', 'LDX', '01', ';RESTORE X'),
        ('02CC', 'A5 00', '', 'LDA', '00', ';RESTORE A'),
        ('02CE', '40', '', 'RTI', '', ';RETURN TO PROGRAM'),
        ('02CF', 'A5 04', 'MODPC', 'LDA', '04', ';LOAD PCL IN A'),
        ('02D1', 'F0 07', '', 'BEQ', 'ALTER1', ';BRANCH IF PCL = 0'),
        ('02D3', 'C6 04', 'ALT1', 'DEC', '04', ';SET PCL = PCL-1'),
        ('02D5', 'F0 08', '', 'BEQ', 'ALTER2', ';BRANCH IF PCL = 0'),
        ('02D7', 'C6 04', 'ALT2', 'DEC', '04', ';SET PCL = PCL-2'),
        ('02D9', '60', '', 'RTS', '', ';RETURN FROM SUBROUTINE'),
        ('02DA', 'C6 05', 'ALTER1', 'DEC', '05', ';SET PCH = PCH-1'),
        ('02DC', '4C D3 02', '', 'JMP', 'ALT1', ';JUMP TO ALT1'),
        ('02DF', 'C6 05', 'ALTER2', 'DEC', '05', ';SET PCH = PCH-1'),
        ('02E1', '4C D7 02', '', 'JMP', 'ALT2', ';JUMP TO ALT2'),
        ('', '', '', 'END', '', ''),
    ])),
]
# page 211 (the August 1976 issue's monitor for the 6502: a zero-slashing Teletype, whose R's leg is often broken,
# so its R's aren't read)
def M(a, b, label, op, mode, oper=''):
    return f'{a}/ {b:<10}{label:<7}{op} {(mode + " ").ljust(6)}{oper}'.rstrip().replace('R', X)
def MS(rows): return [M(*r) for r in rows]
DDJ_1976_08_P20 = [
    ((60, 1250, 1065, 1925), MS([
        ('FF00', 'A9 03', 'MAIN', 'LDA', '(IMM)', '03'), ('FF02', '8D 00 FC', '', 'STA', '(ABS)', 'FC00'),
        ('FF05', 'A9 B1', '', 'LDA', '(IMM)', 'B1'), ('FF07', '8D 00 FC', '', 'STA', '(ABS)', 'FC00'),
        ('FF0A', 'A2 FF', '', 'LDX', '(IMMF)', ' FF'), ('FF0C', '9A', '', 'TXS', '(IMP)'),
        ('FF0D', '20 5E FF', '', 'JSR', '(ABS)', 'CRLF'), ('FF10', '20 C6 FF', '', 'JSR', '(ABS)', 'INPT'),
        ('FF13', 'AA', '', 'TAX', '(IMP)'), ('FF14', '20 4F FF', '', 'JSR', '(ABS)', 'SPAC'),
        ('FF17', 'E0 4C', '', 'CPX', '(IMM)', '4C'), ('FF19', 'F0 09', '', 'BEQ', '(REL)', 'LOAD'),
        ('FF1B', 'E0 50', '', 'CPX', '(IMM)', '50'), ('FF1D', 'F0 14', '', 'BEQ', '(REL)', 'PRNT'),
        ('FF1F', 'E0 47', '', 'CPX', '(IMM)', '47'), ('FF21', 'D0 E7', '', 'BNE', '(REL)', 'FF0A'),
        ('FF23', '40', '', 'RTI', '(IMP)')])),
    ((60, 1250, 1975, 2330), MS([
        ('FF24', '20 69 FF', 'LOAD', 'JSR', '(ABS)', 'ADDR'), ('FF27', '20 77 FF', '', 'JSR', '(ABS)', 'FILL'),
        ('FF2A', '91 FE', '', 'STA', '(IND,Y)', 'FE'), ('FF2C', 'C8', '', 'INY', '(IMP)'),
        ('FF2D', 'D0 F8', '', 'BNE', '(REL)', 'FF2D'), ('FF2F', 'E6 FF', '', 'INC', '(ZER)', '00FF'),
        ('FF31', 'D0 F4', '', 'BNE', '(REL)', 'FF27')])),
    ((60, 1250, 2380, 2880), MS([
        ('FF33', '20 69 FF', 'PRNT', 'JSR', '(ABS)', 'ADDR'), ('FF36', '20 5E FF', '', 'JSR', '(ABS)', 'CRLF'),
        ('FF39', 'A9 F8', '', 'LDA', '(IMM)', 'F8'), ('FF3B', '85 FD', '', 'STA', '(ZER)', '00FD'),
        ('FF3D', '20 4C FF', '', 'JSR', '(ABS)', 'MEML'), ('FF40', 'E6 FD', '', 'INC', '(ZER)', '00FD'),
        ('FF42', 'D0 F9', '', 'BNE', '(REL)', 'FF3D'), ('FF44', 'AD 00 FC', '', 'LDA', '(ABS)', 'FC00'),
        ('FF47', '4A', '', 'LSR', '(ACC)'), ('FF48', '90 EC', '', 'BCC', '(REL)', 'FF36')])),
    ((1270, 2490, 968, 1022), MS([('FF4A', 'B0 BE', '', 'BCS', '(REL)', 'FF0A')])),
    ((1270, 2490, 1070, 1122), MS([('FF4C', '20 88 FF', 'MEML', 'JSR', '(ABS)', 'EMTY')])),
    ((1270, 2490, 1170, 1224), MS([('FF4F', 'A9 20', 'SPAC', 'LDA', '(IMM)', '20')])),
    ((1270, 2490, 1272, 1676), MS([
        ('FF51', '48', 'OUTP', 'PHA', '(IMP)'), ('FF52', 'AD 00 FC', '', 'LDA', '(ABS)', 'FC00'),
        ('FF55', '4A', '', 'LSR', '(ACC)'), ('FF56', '4A', '', 'LSR', '(ACC)'),
        ('FF57', '90 F9', '', 'BCC', '(REL)', 'FF52'), ('FF59', '68', '', 'PLA', '(IMP)'),
        ('FF5A', '8D 01 FC', '', 'STA', '(ABS)', 'FC01'), ('FF5D', '60', '', 'RTS', '(IMP)')])),
    ((1270, 2490, 1778, 2026), MS([
        ('FF5E', 'A9 0D', 'CRLF', 'LDA', '(IMM)', '0D'), ('FF60', '20 51 FF', '', 'JSR', '(ABS)', 'OUTP'),
        ('FF63', 'A9 0A', '', ' LDA', '(IMM)', '0A'), ('FF65', '20 51 FF', '', 'JSR', '(ABS)', 'OUTP'),
        ('FF68', '60', '', 'RTS', '(IMP)')])),
    ((1270, 2490, 2080, 2128), MS([('FF69', '20 77 FF', 'ADDR', 'JSR', '(ABS)', 'FILL')])),
    ((1270, 2490, 2230, 2530), MS([
        ('FF69', '20 77 FF', 'ADDR', 'JSR', '(ABS)', 'FILL'), ('FF6C', '85 FF', '', 'STA', '(ZER)', '00FF'),
        ('FF6E', '20 77 FF', '', 'JSR', '(ABS)', 'FILL'), ('FF71', 'A8', '', 'TAY', '(IMP)'),
        ('FF72', 'A9 00', '', 'LDA', '(IMM)', '00'), ('FF76', '60', '', 'RTS', '(IMP)')])),
    ((1270, 2490, 2630, 2880), MS([
        ('FF77', '20 98 FF', 'FILL', 'JSR', '(ABS)', 'READ'), ('FF7A', '0A', '', 'ASL', '(ACC)'),
        ('FF7B', '0A', '', 'ASL', '(ACC)'), ('FF7C', '0A', '', 'ASL', '(ACC)'), ('FF7D', '0A', '', 'ASL', '(ACC)')])),
]
# page 212 (its end; the column beside it is the newsletter's)
DDJ_1976_08_P21 = [
    ((40, 1260, 135, 490), MS([
        ('FF7E', '85 FC', '', 'STA', '(ZER)', '00FC'), ('FF80', '20 98 FF', '', 'JSR', '(ABS)', 'READ'),
        ('FF83', '29 0F', '', 'AND', '(IMM)', '0F'), ('FF74', '85 FE', '', 'STA', '(ZER)', '00FE'),
        ('FF83', '29 0F', '', 'AND', '(IMM)', '0F'), ('FF85', '65 FC', '', 'ADC', '(ZER)', '00FC'),
        ('FF87', '60', '', 'RTS', '(IMP)')])),
    ((40, 1260, 535, 945), MS([
        ('FF88', 'B1 FE', 'EMTY', 'LDA', '(IND,Y)', 'FE'), ('FF8A', '20 B5 FF', '', 'JSR', '(ABS)', 'UNPK'),
        ('FF8D', 'B1 FE', '', 'LDA', '(IND,Y)', 'FE'), ('FF8F', '20 B9 FF', '', 'JSR', '(ABS)', 'UNPI'),
        ('FF92', 'C8', '', 'INY', '(IMP)'), ('FF93', 'D0 02', '', 'BNE', '(REL)', 'FF97'),
        ('FF95', 'E6 FF', '', 'INC', '(ZER)'), ('FF97', '60', '', 'RTS', '(IMP)')])),
    ((40, 1260, 995, 1700), MS([
        ('FF98', '20 C6 FF', 'READ', 'JSR', '(ABS)', 'INPT'), ('FF9B', 'C9 52', '', 'CMP', '(IMM)', '52'),
        ('FF9D', 'D0 03', '', 'BNE', '(REL)', 'FFA2'), ('FF9F', '4C 00 FF', '', 'JMP', '(ABS)', 'MAIN'),
        ('FFA2', 'C9 30', '', 'CMP', '(IMM)', '30'), ('FFA4', '30 F2', '', 'BMI', '(REL)', 'FF4A'),
        ('FFA6', 'C9 3A', '', 'CMP', '(IMM)', '3A'), ('FFA8', '30 0B', '', 'BMI', '(REL)', 'FFB5'),
        ('FFAA', 'C9 41', '', 'CMP', '(IMM)', '41'), ('FFAC', '30 EA', '', 'BMI', '(REL)', 'FF4A'),
        ('FFAE', 'C9 46', '', 'CMP', '(IMM)', '46'), ('FFB0', '10 E6', '', 'BPL', '(REL)', 'FF4A'),
        ('FFB2', 'E9 07', '', 'SBC', '(IMM)', '07'), ('FFB4', '60', '', 'RTI', '(IMP)')])),
    ((40, 1260, 1750, 1952), MS([
        ('FFB5', '4A', 'UNPK', 'LSR', '(ACC)'), ('FFB6', '4A', '', 'LSR', '(ACC)'),
        ('FFB7', '4A', '', 'LSR', '(ACC)'), ('FFB8', '4A', '', 'LSR', '(ACC)')])),
    ((40, 1260, 2002, 2305), MS([
        ('FFB9', '29 0F', 'UNPI', 'AND', '(IMM)', '0F'), ('FFBB', '69 30', '', 'ADC', '(IMM)', '30'),
        ('FFBD', 'C9 3A', '', 'CMP', '(IMM)', '3A'), ('FFBF', '30 02', '', 'BMI', '(REL)', 'FFC3'),
        ('FFC1', '69 07', '', 'ADC', '(IMM)', '07'), ('FFC3', '20 51 FF', '', 'JSR', '(ABS)', 'OUTP')])),
    ((40, 1260, 2352, 2748), MS([
        ('FFC6', 'AD 00 FC', 'INPT', 'LDA', '(ABS)', 'FC00'), ('FFC9', '4A', '', 'LSR', '(ACC)'),
        ('FFCA', '90 FA', '', 'BCC', '(REL)', ' FFC6'), ('FFCC', 'AD 01 FC', '', 'LDA', '(ABS)', 'FC01'),
        ('FFCF', '29 7F', '', 'AND', '(IMM)', '7F'), ('FFD1', 'C9 7F', '', 'CMP', '(IMM)', '7F'),
        ('FFD3', 'F0 F1', '', 'BEQ', '(REL)', 'FFC6'), ('FFD5', '4C 51 FF', '', 'JMP', '(ABS)', 'OUTP')])),
]

TELETYPE += (page('pcc-1972-10-p7.jpg', (3050, 1300), 58, PCC_1972_10_P7)
             + page('pcc-1972-10-p8.jpg', (1630, 1900), 56, PCC_1972_10_P8)
             + page('pcc-1973-05-p5.jpg', (280, 1250), 46, PCC_1973_05_P5)
             + page('pcc-1973-03-p2.jpg', (200, 1480), 36, PCC_1973_03_P2)
             + page('pcc-1973-03-p11.jpg', (550, 2050), 58, PCC_1973_03_P11)
             + page('pcc-1973-03-p12.jpg', (380, 900), 58, PCC_1973_03_P12)
             + page('pcc-1973-03-p20.jpg', (480, 4850), 40, PCC_1973_03_P20)
             + page('ddj-1976-03-p17.jpg', (300, 1300), 30.25, DDJ_1976_03_P17)
             + page('ddj-1976-03-p18.jpg', (280, 380), 30.25, DDJ_1976_03_P18)
             + page('ddj-1976-03-p19.jpg', (400, 420), 30.25, DDJ_1976_03_P19)
             + page('ddj-1976-08-p20.jpg', (40, 940), 30.8, DDJ_1976_08_P20)
             + page('ddj-1976-08-p21.jpg', (20, 100), 30.8, DDJ_1976_08_P21))


# Teletype Fresh Ribbon: the Model 33's type as it prints with a fresh ribbon, a light slab serif (PCC's
# heavily inked printouts are of the same design; the book's are of the other, Murray).  Its sources are a
# Teletype's printout reproduced crisply in Dr. Dobb's Journal (September 1976), and a photograph of a Model 33
# printing a bulletin board's messages in 2019, flattened by tools/flatten.py
# Dr. Dobb's Journal vol. 1 no. 8 (September 1976), page 28: The Bouncing Beastie's listing, page coordinates
DDJ_LEFT = ['0000 31 A1 00', '0003 3E 00', '0005 D3 8C', '0007 21 00 88', '000A 36 20', '000C 23', '000D 7C',
        '000E FE 8C', '0010 C2 0A 00', '0013 21 20 8A', '0016 36 07', '0018 78', '0019 E6 03', '001B CA 24 00',
        '001E 01 FF 1F', '0021 C3 27 00', '0024 01 FF 0F', '0027 0B', '0028 78', '0029 FE 07', '002B C2 27 00',
        '002E 36 2A', '0030 CD 72 00', '0033 47', '0034 E6 01', '0036 C4 5E 00', '0039 78', '003A E6 02',
        '003C C4 69 00', '003F 78', '0040 E6 40', '0042 C4 4E 00', '0045 78', '0046 E6 80', '0048 C4 56 00',
        '004B C3 16 00', '004E 23', '004F 7C', '0050 FE 8C', '0052 C0', '0053 26 88', '0055 C9']
# the source beside it, each line in its own box: braces, arrows and asterisks are drawn beside its lines.
# (number, label, statement, where it ends in the page's x)
DDJ_RIGHT = [('0900', '', 'LXI 6,AR+6', 1250), ('1000', '', 'MVI A,0', 1185), ('1010', '', 'OUT 8CH', 1175),
         ('1020', 'AG', 'LXI H,8800H', 1352), ('1030', 'ST', 'MVI M,20H', 1290), ('1040', '', 'INX H', 1115),
         ('1050', '', 'MOV A,H', 1175), ('1060', '', 'CPI 8CH', 1175), ('1070', '', 'JNZ ST', 1135),
         ('2000', 'N1', f'LXI H,8A20{X}', 1352), ('2010', 'N2', 'MVI M,7', 1230), ('2020', 'N4', 'MOV A,B', 1235),
         ('2023', '', 'ANI 3', 1085), ('2025', '', 'JZ N5', 1105), ('2027', '', 'LXI B,1FFFH', 1290),
         ('2030', '', 'JMP N3', 1135), ('2033', 'N5', 'LXI B,0FFFH', 1352), ('2040', 'N3', 'DCX B', 1170),
         ('2050', '', 'MOV A,B', 1175), ('2055', '', 'CPI A,0', 1175), ('2060', '', 'JNZ N3', 1135),
         ('2900', '', 'MVI M,2AH', 1235), ('3000', '', 'CALL RND', 1205), ('3010', '', 'MOV B,A', 1178),
         ('3020', '', 'ANI 1', 1085), ('3025', '', 'CNZ UP', 1140), ('3030', '', 'MOV A,B', 1175),
         ('3035', '', 'ANI 2', 1110), ('3036', '', 'CNZ DN', 1140), ('3040', '', 'MOV A,B', 1175),
         ('3050', '', f'ANI 40{X}', 1185), ('3055', '', 'CNZ RT', 1140), ('3060', '', 'MOV A,B', 1175),
         ('3065', '', f'ANI 80{X}', 1185), ('3070', '', 'CNZ LF', 1140), ('5000', '', 'JMP N2', 1140),
         ('8100', 'RT', 'INX H', 1178), ('8110', '', 'MOV A,H', 1175), ('8120', '', 'CPI 8CH', 1175),
         ('8130', '', 'RNZ', 1065), ('8140', '', 'MVI H,88H', 1235), ('8190', '', 'RET', 1080)]
def ddj_row(k): return 737 + 50 * k
DDJ_1976_09_P28 = [((20, 460, ddj_row(0) - 28, ddj_row(41) + 28), DDJ_LEFT)] + [
    ((765, x1, ddj_row(k) - 26, ddj_row(k) + 26), [f'{n} {lab:<2} {s}' if lab else f'{n}  {s}'])
    for k, (n, lab, s, x1) in enumerate(DDJ_RIGHT)]

RESAMPLE['ddj-1976-09-p28.jpg'] = 60 / 30.5; RESAMPLE['asr33-photo-flat.png'] = 1.0

def crop(scan, off, blocks):
    (ox, oy) = off
    return [(scan, (x0 - ox, x1 - ox, y0 - oy, y1 - oy), 10, texts, dict(ref='all')) for (x0, x1, y0, y1), texts in blocks]

import flatten
FRESH = crop('ddj-1976-09-p28.jpg', (0, 680), DDJ_1976_09_P28) + [
    ('asr33-photo-flat.png', (0, 4400, 100 * (i + 1) - 50, 100 * (i + 1) + 40), 10, [t],
     # (the row of equals signs: its baseline where the photograph's other lines' fall in their blocks)
     dict(ref='all', base=71, H=61) if set(t) == {'='} else dict(ref='all'))
    for i, (_, _, _, _, t, *_) in enumerate(flatten.LINES)]


# Teletype Light: the Model 33's design, as Fresh Ribbon's, printed light and sharp.  Its source is the
# Teletype sessions shown in DEC's TSS/8 user's guide, whose Teletype slashes its zero and prints its O plain, as
# the book's does; each page image cropped to its sessions (tss8-p<image>.jpg, its corner in the page image below)
# DEC, TSS/8 Time-Sharing System User's Guide (DEC-T8-MRFA-D, 1970): the Teletype's sessions shown in it, in
# the scans' pixels (page images 5117 x 6601, a character 50.5 px wide).  Its Teletype slashes its zero and
# prints its O plain, as the book's does.  Statement labels and comment letters alone in their columns are left out.
def L8(*f): return ''.join(f'{x:<8}' for x in f[:-1]) + f[-1]
def PAL(a, c, l='', op='', cm=''): return f'{a:<8}{c:<8}{l:<8}{op:<16}{cm}'.rstrip()
TSS8 = {
  '0048': [
    ((1560, 4300, 3380, 5310), [
        'FORTRAN PROGRAM TO READ 10 VALUES FROM A DISK FILE,',
        'COMPUTE THEIR SQUARES, AND WRITE THE SQUARES OUT TO',
        'A SECOND DISK FILE.',
        'DEFINE DISK', 'DIMENSION A(10)', 'DO 20 I=1,10', 'READ 3,10,A(I)', 'FORMAT (E)', 'CONTINUE',
        'DO 30 I=1,10', 'A(I)=A(I)**2', 'CONTINUE', 'DO 40 I=1,10', 'WRITE 3,10,A(I)', 'CONTINUE',
        'STOP', 'END']),
    ((1100, 1700, 5370, 5460), ['.R FORT']),
    ((1150, 1950, 5540, 5710), ['INPUT:SQUARE', 'OUTPUT:'])],
  '0049': [
    ((1080, 1800, 460, 630), ['INPUT:DATA1', 'OUTPUT:DATA2']),
    ((1100, 1320, 800, 880), ['↑BS']),
    ((1090, 1500, 1475, 1560), ['.R EDIT']),     # (its INPUT and OUTPUT lines aren't found apart)
    ((1380, 3000, 2320, 5630), [
        'MATRIX MULTIPLIER', 'DIMENSION A(36), B(36), C(36)', 'TYPE 200', 'TYPE 201', 'READ 1,1,I',
        'FORMAT (I)', 'TYPE 202', 'DO 10 M=1,I', 'DO 10 N=1,I', 'INDX=M+I*(N-1)', 'READ 1,2,A(INDX)',
        'FORMAT (E)', 'CONTINUE', 'TYPE 15', 'FORMAT (/)', 'TYPE 202', 'DO 20 M=1,I', 'DO 20 N=1,I',
        'INDX=M+I*(N-1)', 'READ 1,2,B(INDX)', 'C(INDX)=0', 'CONTINUE', 'DO 30 M=1,I', 'DO 30 N=1,I',
        'DO 30 K=1,I', 'IC=N+I*(M-1)', 'IA=M+I*(K-1)', 'IB=K+I*(N-1)', 'C(IC)=C(IC)+A(IA)*B(IB)', 'CONTINUE',
        'TYPE 15', 'DO 40 M=1,I', 'TYPE 21', 'DO 40 N=1,I', 'INDX=N+I*(M-1)', 'TYPE 2, C(INDX)', 'CONTINUE',
        'FORMAT (/)', 'TYPE 15'])],
  '0050': [
    ((1480, 3300, 540, 880), ['FORMAT (/,"MATRIX MULTIPLIER",/)', 'FORMAT ("DIMENSION IS:")',
                              'FORMAT (/,"ENTER MATRIX",/)', 'END']),
    ((1100, 1360, 540, 800), ['200', '201', '202']),
    ((1100, 1320, 1030, 1110), ['↑BS']),
    ((1100, 1520, 1275, 1360), ['.R FORT']),
    ((1480, 2500, 1440, 2630), ['INPUT:MTRIX*', 'OUTPUT:', 'MATRIX MULTIPLIER', 'DIMENSION IS:3', 'ENTER MATRIX',
                                '12 23 34', '11 21 13', '10 20 30', 'ENTER MATRIX', '1.2 1.2 3.1', '.01 121 12.',
                                '111 1.2 343']),
    ((1480, 3850, 2680, 2950), ['0.378863E+4      0.283820E+4      0.119751E+5',
                                '0.145641E+4      0.256979E+4      0.474510E+4',
                                '0.334219E+4      0.246800E+4      0.105610E+5']),
    ((1540, 1760, 3030, 3110), ['↑BS'])],
  '0055': [
    ((1090, 1500, 1555, 1645), ['.R PALD']),
    ((1090, 1760, 1725, 1975), ['INPUT:TYPE2', 'OUTPUT:BIN2', 'OPTION:']),
    ((1060, 1720, 2060, 2560), [L8('COUNT', '0415'), L8('CRLF', '0417'), L8('LCCP', '0406'), L8('OUT', '0425'),
                                L8('REG', '0416'), L8('START', '0400')]),
    ((1040, 4500, 2650, 5700), [
        ' ' * 16 + '/PROGRAM TO TYPE OUT "0123456789"', ' ' * 16 + '*0400',
        PAL('0400', '7200', 'START,', 'CLA'), PAL('0401', '4217', '', 'JMS CRLF'), PAL('0402', '1377', '', 'TAD (-12)'),
        PAL('0403', '3215', '', 'DCA COUNT'), PAL('0404', '1376', '', 'TAD (260)', '/ASCII CODE FOR ZERO (0)'),
        PAL('0405', '3216', '', 'DCA REG'), PAL('0406', '1216', 'LOOP,', 'TAD REG'), PAL('0407', '4225', '', 'JMS OUT'),
        PAL('0410', '2216', '', 'ISZ REG'), PAL('0411', '2215', '', 'ISZ COUNT'), PAL('0412', '5206', '', 'JMP LOOP'),
        PAL('0413', '4217', '', 'JMS CRLF'), PAL('0414', '7402', '', 'HLT'), PAL('0415', '0000', 'COUNT,', '0'),
        PAL('0416', '0000', 'REG,', '0'), PAL('0417', '0000', 'CRLF,', '0'),
        PAL('0420', '1375', '', 'TAD (215)', '/ASCII FOR CARRIAGE RETURN'), PAL('0421', '4225', '', 'JMS OUT'),
        PAL('0422', '1374', '', 'TAD (212)', '/LINE FEED'), PAL('0423', '4225', '', 'JMS OUT'),
        PAL('0424', '5617', '', 'JMP I CRLF'), PAL('0425', '0000', 'OUT,', '0'), PAL('0426', '6046', '', 'TLS'),
        PAL('0427', '6041', '', 'TSF'), PAL('0430', '5227', '', 'JMP .-1'), PAL('0431', '7200', '', 'CLA'),
        PAL('0432', '5625', '', 'JMP I OUT'), PAL('0574', '0212'), PAL('0575', '0215'), PAL('0576', '0260'),
        PAL('0577', '7766'), '↑BS'])],
  '0033': [
    ((1100, 1400, 3400, 3490), ['LIST']),
    ((1120, 3650, 3505, 4930), [
        ' 10 REM - PROGRAM TO COMPUTE INTEREST ON A LOAN', ' 20 PRINT "INTEREST IN PERCENT";', ' 30 INPUT J',
        ' 40 LET J=J/100', ' 50 PRINT "AMOUNT OF LOAN";', ' 60 INPUT A', ' 70 PRINT "NUMBER OF YEARS";', ' 80 INPUT N',
        ' 90 PRINT "NUMBER OF PAYMENTS PER YEAR";', '100 INPUT M', '110 LET N=N*M', '120 LET I=J/M', '130 LET B=1+I',
        '140 LET R=A*I/(1-1/B↑N)', '150 PRINT "MONTHLY PAYMENT ="R', '160 PRINT "TOTAL INTEREST ="R*N-A', '170 END'])],
  '0079': [
    ((1030, 2900, 510, 2800), [
        'OPTION - LIST', 'DEVICE -', 'DISK FILES FOR USER 5440 ON 13-OCT-69.', L8('NAME', 'SIZE', 'PROT', 'DATE'),
        'TOTAL DISK SEGMENTS: 0', 'OPTION- COPY', 'INPUT- D5:SOLVE', 'OUTPUT- ABCD', 'OPTION- LIST', 'DEVICE-',
        'DISK FILES FOR USER 5440 ON 13-OCT-69.', L8('NAME', 'SIZE', 'PROT') + '   DATE',
        'ABCD       1    12      13-OCT-69', 'TOTAL DISK SEGMENTS: 1', 'OPTION- ↑BS', '.RELEASE D 5'])],
  '0068': [
    ((1030, 2500, 650, 1850), [
        'BUSY DEVICES', L8('DEVICE', 'JOB', 'WHY'), L8('R', '1', 'AS+INIT'), L8('P', '3', 'AS'), L8('D0', '3', 'AS'),
        L8('D5', '2', 'AS+INIT'), '412 FREE DISC SEGMENTS', '↑BS'])],
  '0044': [
    ((1070, 1750, 2370, 2545), ['*ERASE ALL', '*↑BUNDUPLEX']),
    ((1460, 2000, 3295, 3385), ['*↑BDUPLEX']),
    ((1070, 1750, 3545, 3725), ['*WRITE ALL', 'C-FOCAL,1969']),
    ((1070, 3650, 3780, 4315), ['01.05 C PROGRAM TO CALCULATE THE HYPOTENUSE OF A',
                                '01.06 C RIGHT TRIANGLE GIVEN THE TWO SIDES', '01.10 ASK "SIDES OF TRIANGLE ARE" A,B',
                                '01.20 SET C=FSQT(A↑2+B↑2)', '01.30 TYPE "HYPOTENUSE IS" C,!', '01.40 GOTO 1.1'])],
  '0034': [
    ((1080, 2850, 560, 1440), ['READY', 'RUN', 'INTEREST IN PERCENT? 8', 'AMOUNT OF LOAN? 25000', 'NUMBER OF YEARS? 20',
                               'NUMBER OF PAYMENTS PER YEAR? 12', 'MONTHLY PAYMENT = 209.1103',
                               'TOTAL INTEREST = 25186.46'])],
  '0067': [
    ((1080, 4000, 4215, 4400), ['STATUS OF TSS/8.19 DEC PDP-8 #1 AT 10:27:33 ON 13 OCT 69', 'UPTIME 84:12:33']),
    ((1070, 2600, 5640, 5770), ['SWAPPING  28K  FREE CORE=238'])],
}
TSS8_CORNER = {'0048': (1040, 3320), '0049': (1020, 400), '0050': (1040, 480), '0055': (980, 1495),
               '0033': (1040, 3340), '0079': (970, 450), '0068': (970, 590),
               '0044': (1010, 2310), '0034': (1020, 500), '0067': (1010, 4155)}
LIGHT = [b for n, blocks in TSS8.items() for b in page(f'tss8-p{n}.jpg', TSS8_CORNER[n], 50.5, blocks)]
for n in TSS8: del PAGES[f'tss8-p{n}.jpg']      # (the face's main source, not a newsletter's: see build.py)

# What the guide shows fewer than twice comes from three other printouts (Bemer's memo is in Murray, the
# other two in the guide's design), each page's prints thinned or thickened to the guide's stroke and scaled to its
# capitals (build.py's matched()).  The memo's and Interface's Teletypes slash the letter O and print the zero
# plain: those two are read apart, as Ø and ◯, and left out, as the newsletters' are.
BEMER_1966_09 = [
    ((452, 2400, 236, 950), [
        'REVISED ASCII THRU ACCELERATED PROCEDURES IN ORDER TO REPLACE',
        'VERSION ASA WAS HOLDING WITH A NEW ONE IDENTICAL TO THAT APPROVED',
        'IN PARIS BY SC2 OF TC97 IN 66 APRIL (SEE MY REPORT THAT MTG).',
        f'LARGE SCREAMS FRO{X} PROGRAMMING COMMUNITY, MOSTLY SHARE ABETTED BY',   # (its M underlined by hand)
        'IBM, THAT PROGRAMMING CONSIDERATIONS FOR A WIDELY-USED LANGUAGE',
        '(PL-I) WERE IGNORED. SHRE REPRESENTATIVE AT MEETING, B. FADEN,',
        'REFUSED ANY TYPE OF COMPROMISE WHICH X3.2 HAD READY. MANY LETTERS',
        'IN HAND WITH ALMOST IDENTICAL WORDING, OBVIOUSLY A POLITICAL PLOY.',
        'X3 WAS INCENSED AT INTRACTABILITY, AND TOOK MY EVIDENCE THAT THEIR',
        'NEEDS HAD BEEN CONSIDERED AS FAR BACK AS MAY 62, AND SENT IT THRU',
        'TO ASA AS A REVISED STANDARD. VERY IMPORTANT TO NOT UPSET INTER-',
        'NATIONAL APPLE CART, AS CCITT ALREADY REFERS TO THIS VERSION AS',
        'THEIR LPHABET NUMBER 3, REQUIRES APPROVAL OF 19 DEPARTMENTS OF',
        'STATE, NOT JUST ISO AND NATIONAL STANDARDS BODIES. I BREATHED',
        'SIGH OF RELIEF.']),
    ((452, 2400, 990, 1615), [
        'PROPOSAL ON FLOOR TO ADOPT ENVIRONMENT AS B8=0, CONSISTENT WITH',
        'PROPOSED MAG TAPE STANDARD. IBM, WHO HAD FAILED BOTH IN THE ORIG-',
        'INAL B8=0 AND THEN IN THE ECMA COMPROMISE, TRIED NEW TACTICS,',
        'PERSUADING WALTER CARLSON OF D.O.D. THAT EMBODYING IN MAG TAPE',
        'STANDARD AUTOMATICALLY DEFINED ENVIRONMENT IN ALL MEDIA, AND THIS',
        'TOPIC HAD NOT BEEN FULLY CONSIDERED AT THIS TIME. J. HADDAD OF',
        'IBM PUSHED THIS ARGUMENT, ALTHO X3.2 HAD IN FACT CONSIDERED, BUT',
        'ON OWN INITIATIVE AND NOT BY X3 DIRECTIVE, THEREFORE INVALIDATED.',
        'MUCH RGUMENT AND PROPOSAL BY UNIVAC MAN THAT CODE BE UNIQUELY',
        'ASSIGNED FOR ANY ENVIRONMENT, POINTING OUT THAT HOLLERITH CARD',
        'CODE BY NO MEANS HAD TO STICK TO THE ENVIRONMENT PRESUMABLY DEFINED',
        'BY MAG TAPE STANDARD. MORE OR LESS AGREED, LIKE MOTHERHOOD, AND',
        'MAG TAPE DOCUMENT SENT OUT FOR 3-MONTH LETTER BALLOT.']),
    ((452, 2400, 1660, 2235), [
        'DOUBT GENERATED BY CARLSON WAS OBVIOUSLY SHARED BY MANY MEMBERS',
        'WITH LESS TECHNICAL KNOWLEDGE OF WORK. I PREDICT IT WILL NOT PASS',
        'ON LETTER BALLOT. I BROUGHT UP FACT THAT ECMA COMPROMISE DID NOT',
        'NECESSARILY RESTRICT B8 TO ZERO. IT COULD ALSO BE 1. I SAID -',
        '"WITHOUT COMMITTING IBM--" (LAUGHS) "IT SEEMS THAT IBM HAS ALWAYS',
        'BOGGLED ON THE CODES BUILT INTO 360 HARDWARE FOR THEIR EDIT COM-',
        'MANDS. B8=1 SHOULD ALLOW A GRACEFUL COMPROMISE."  MINDLIN OF',
        f'NCR ASKED HADDAD IF THEY HAD STUDIED THIS{X} AND HADDAD OF COURSE',   # (a pen mark on its comma)
        'REPLIED NO (PROBABLY UNTRUE, SINCE I BROACHED THE POSSIBIL-',
        'ITY BECAUSE I HAD HEARD THAT IBM MIGHT CONCEDE ON THIS BASIS).',
        'MINDLIN ASKED WOULD THEY STUDY IT.  HADDAD SAID NO, BECAUSE THE',
        'B8=0 VERSION HAD ALREADY BEEN APPROVED FOR LETTER BALLOT.']),
    ((452, 2400, 2280, 2665), [
        f'RATHER THAN WAIT FOR 3-MONTH BALLOT {X}O SHOW FAILURE, AND THEN CAST',  # (a pen mark on its T)
        'AROUND FOR COMPROMISES, I AM PUSHING (WITH MINDLIN) FOR X3.2 TO',
        'TAKE IT UP AS FAST AS POSSIBLE AND BE PREPARED FOR THIS EVENTUALITY.',
        'HAVE TOLD PHILIPS AND GOODSTAT OF THIS PLAN. I DREW DIAGRM FOR X3',
        'TO INDICATE THAT ANY INDECISION AT THIS TIME WOULD GUARANTEE IBM',
        'EBCDIC CODE A WINNER. SETTING BIT TO ONE IS JUST PASSIVE ELECTRONIC',
        'INVERSION, BY NO MEANS SUCH A DISASTER AS HAVING EBCDIC WIN, WHICH',
        'WOULD CLOBBER THE 140 AND OTHER PRODUCTS.']),
    ((452, 2400, 2710, 2995), [
        'BELIEVE I HAVE BEEN LARGELY INSTRUMENTAL IN WINNING OVER IBM IN',
        'BIT ORDER OF TRANSMISSION AND IN ECMA COMPROMISE. FEEL THAT THIS',
        'CAN ALSO BE A WINNER AT B8=1. MUST TAKE A LOT OF CAREFUL PLANNING',
        f'TO ENSURE, AND I BELI{X}VE I HAVE THE BEST RESOURCES WITHIN G.E.',   # (a mark on its E)
        "THEREFORE PLAUSIBLE FOR ME TO TAKE PUENTE'S SEAT ON X3 AS I TOLD",
        f'YOU, AT LEA{X}{X} FOR THIS CRITICAL PERIOD.']),                  # (a dash drawn through S and T)
    ((452, 2400, 3045, 3140), [
        'OTHER BUSINESS OF MUCH LESSER CONSEQUENCE AND NOT CONTROVERSIAL',
        'OR DANGEROUS TO US.']),
    ((1250, 1600, 3140, 3195), ['R.W.BEMER']),
]
LIGHT += page('bemer-1966-09.jpg', (0, 0), 28.4, [(b, OS(t)) for b, t in BEMER_1966_09])

# Interface (Southern California Computer Society) vol. 1 no. 6 (May 1976), page 25: an ISIS 8080 assembler
# listing printed more heavily, on a Teletype whose letter O is slashed and whose zero is plain (read apart by
# OS()).  Its fields at columns 0, 5, 14, 22 and 38; its lines 99.5 px apart in the scan, the first at
# y 788; each line read in its own box.  (Lines of a semicolon alone are left out: the reader needs two prints.)
def F(a, c, l, op, cm=''): return f'{a:<5}{c:<9}{l:<8}{op:<16}{cm}'.rstrip()
def C(cm): return ' ' * 14 + cm
INTERFACE_1976_05_P25_LINES = [
    (0, F('0022', '210C00', 'L1:', 'LXI H,12', ';START AT 12 FOR OVERHEAD')),
    (1, F('0025', '23', 'L2:', 'INX H', ';COUNTER INCREMENTED EACH CYCLE')),
    (2, F('0026', '7F', '', 'MOV A,A', ';USED TO PROVIDE 5 CLOCKS')),
    (3, F('0027', 'DBF5', '', 'IN PTIN', ';GET DATA')),
    (4, F('0029', 'A2', '', 'ANA D', f';MASKS OFF 7 MSB (REG D {X} 1)')),     # (its = smudged)
    (5, F('002A', 'BB', '', 'CMP E', ';CHECK FOR A CHANGE')),
    (6, F('002B', 'CA2500', '', 'JZ L2', ';NO CHANGE YET')),
    (7, F('002E', '5F', '', 'MOV E,A', ';SAVE NEW BIT')),
    (8, F('002F', 'E5', '', 'PUSH H', ';SAVE CYCLE COUNTER VALUE')),
    (9, F('0030', 'CDCA00', '', 'CALL DBOUN', ';DEBOUNCE THE INPUT')),
    (10, F('0033', '05', '', 'DCR B', ';COUNT THIS BIT')),
    (11, F('0034', 'C22200', '', 'JNZ L1', ';GO TO NEXT BIT')),
    (12, F('0037', 'E1', 'AVG1:', 'POP H', ';GET LAST CYCLE VALUE')),
    (13, F('0038', '0603', '', 'MVI B,3', ';USE TO COUNT NEXT 3 VALUES')),
    (14, F('003A', 'D1', 'AVG2:', 'POP D', ';GET ANOTHER VALUE')),
    (15, F('003B', '19', '', 'DAD D', ';ADD TO PREVIOUS SUM (16 BITS)')),
    (16, F('003C', '05', '', 'DCR B', ';FOR NEXT VALUE')),
    (17, F('003D', 'C23A00', '', 'JNZ AVG2', ';GET REMAINING VALUES')),
    (19, C(';TWO SHIFTS ARE USED FOR AVERAGE (DIVIDE BY 4)')),
    (20, C(';AND ONE SHIFT IS USED TO DIVIDE THE VALUE BY 2')),
    (21, C(';TO GET 1/2 OF THE BIT TIME COUNTER VALUE.')),
    (23, F('0040', '0603', '', 'MVI B,3', ';USE TO COUNT SHIFTS')),
    (24, F('0042', 'B7', 'AVG3:', 'ORA A', ';CLEAR CARRY')),
    (25, F('0043', '7C', '', 'MOV A,H', ';GET MOST SIGNIFICANT BYTE')),
    (26, F('0044', '1F', '', 'RAR', ';DIVIDE BY 2')),
    (27, F('0045', '67', '', 'MOV H,A', ';SAVE REMAINING BITS')),
    (28, F('0046', '7D', '', 'MOV A,L', ';GET LEAST SIGNIFICANT BYTE')),
    (29, F('0047', '1F', '', 'RAR', ';DIVIDE BY 2')),
    (30, F('0048', '6F', '', 'MOV L,A', ';SAVE NEW VALUE')),
    (31, F('0049', '05', '', 'DCR B', ';COUNT THIS SHIFT')),
    (32, F('004A', 'C24200', '', 'JNZ AVG3', ';GO DO ALL 3 SHIFTS')),
    (33, F('004D', '220013', '', 'SHLD DLYCT', ';SAVE 1/2 CYCLE VALUE IN RAM')),
    (34, F('0050', '0E55', '', "MVI C,'U'", ";LOAD 'U' FOR OUTPUT ROUTINE")),
    (35, F('0052', 'CD9F00', '', 'CALL DAOUT', ";OUTPUT (ECHO) THE 'U'")),
    (36, F('0055', 'C9', '', 'RET')),
    (38, C(';THE FOLLOWING ROUTINE RECEIVES SERIAL DATA AND')),
    (39, C(';TRANSFORMS IT INTO AN 8 BIT PARALLEL BYTE.')),
    (40, C(';THE INPUT DATA WILL BE IN REG C.')),
    (41, C(';BIT 0 OF INPUT PORT IS USED FOR SERIAL DATA INPUT.')),
    (43, F('0056', '010008', 'DAIN:', 'LXI B,800H', ';SET REG B = 8, CLEAR REG C')),
    (44, F('0059', 'DBF5', 'DAIN2:', 'IN PTIN', ';GET DATA BIT')),
    (45, F('005B', 'E601', '', 'ANI 1', ';TEST LSB ONLY')),
    (46, F('005D', 'C25900', '', 'JNZ DAIN2', ';WAIT FOR START BIT')),
    (47, F('0060', 'CD8200', '', 'CALL DLAY1', ';DELAY 1/2 BIT TIME')),
    (48, F('0063', 'DBF5', '', 'IN PTIN', ';VERIFY START BIT')),
    (49, F('0065', 'E601', '', 'ANI 1', ';TEST LSB AGAIN')),
]
def rows(lines, y0, lead, x0=150, x1=4480):
    return [((x0, x1, int(y0 + lead * k - 46), int(y0 + lead * k + 44)), [t]) for k, t in lines]
INTERFACE_1976_05_P25 = rows(INTERFACE_1976_05_P25_LINES, 788, 99.5)
# page 26: the listing continued, fields at the same columns, lines 99.6 px apart, the first at y 802
INTERFACE_1976_05_P26_LINES = [
    (0, F('0067', 'C25600', '', 'JNZ DAIN', ';IF NOT START BIT, TRY AGAIN')),
    (1, F('006A', 'CD8A00', 'DAIN3:', 'CALL DLAY2', ';DELAY ONE BIT TIME')),
    (2, F('006D', 'DBF5', '', 'IN PTIN', ';GET NEXT BIT')),
    (3, F('006F', 'E601', '', 'ANI 1', ';MASK OTHER 7 BITS')),
    (4, F('0071', 'B1', '', 'ORA C', ';GET PREVIOUS BITS')),
    (5, F('0072', '0F', '', 'RRC', ';ROTATE B0 TO B7')),
    (6, F('0073', '4F', '', 'MOV C,A', ';SAVE ACCUMULATED BITS')),
    (7, F('0074', '05', '', 'DCR B', ';COUNT 8 BITS')),
    (8, F('0075', 'C26A00', '', 'JNZ DAIN3', ';GET NEXT BIT')),
    (9, F('0078', 'CD8A00', '', 'CALL DLAY2', ';DELAY FOR 2 STOP BITS')),
    (10, F('007B', 'CD8A00', '', 'CALL DLAY2')),
    (11, F('007E', 'CD9F00', '', 'CALL DAOUT', ';ECHO CHARACTER BACK TO TERMINAL')),
    (12, F('0081', 'C9', '', 'RET')),
    (14, C(';THE FOLLOWING ARE THE DELAY ROUTINES')),
    (16, F('0082', 'F5', 'DLAY1:', 'PUSH PSW', ';SAVE ACC AND FLAGS')),
    (17, F('0083', 'E5', '', 'PUSH H', ';SAVE H AND L')),
    (18, F('0084', '2A0013', '', 'LHLD DLYCT', ';GET 1/2 CYCLE VALUE')),
    (19, F('0087', 'C39200', '', 'JMP DLAY')),
    (20, F('008A', 'F5', 'DLAY2:', 'PUSH PSW', ';SAVE ACC AND FLAGS')),
    (21, F('008B', 'E5', '', 'PUSH H', ';SAVE H AND L')),
    (22, F('008C', '2A0013', '', 'LHLD DLYCT', ';GET 1/2 CYCLE VALUE')),
    (23, F('008F', '2B', '', 'DCX H', ";THESE 2 DCX'S COMPENSATE")),
    (24, F(f'009{X}', '2B', '', 'DCX H', ';  FOR SUBROUTINE OVERHEAD')),     # (its last 0 smudged)
    (25, F('0091', '29', '', 'DAD H', ';DOUBLE THE 1/2 CYCLE VALUE')),
    (26, F('0092', '7C', 'DLAY:', 'MOV A,H', ';GET MS BYTE')),
    (27, F('0093', 'B5', '', 'ORA L', ';GET LS BYTE')),
    (28, F('0094', 'CA9C00', '', 'JZ DONE', ';ALL BITS ZERO?')),
    (29, F('0097', '00', '', 'NOP', ';TO ADD 4 CLOCK CYCLES')),
    (30, F('0098', '2B', '', 'DCX H', ';COUNT THIS CYCLE')),
    (31, F('0099', 'C39200', '', 'JMP DLAY', ';LOOP AGAIN')),
    (32, F('009C', 'E1', 'DONE:', 'POP H', ';RESTORE H AND L')),
    (33, F('009D', 'F1', '', 'POP PSW', ';RESTORE ACC AND FLAGS')),
    (34, F('009E', 'C9', '', 'RET')),
    (36, C(';THE NEXT ROUTINE CONVERTS AN 8 BIT WORD (BYTE) INTO')),
    (37, C(';A SERIAL DATA STREAM.')),
    (38, C(';THE BYTE TO BE OUTPUT IS IN REG C.')),
    (39, C(';BIT 0 OF OUTPUT PORT IS OUTPUT DATA BIT.')),
    (41, F('009F', '0608', 'DAOUT:', 'MVI B,8', ';BIT COUNTER')),
    (42, F('00A1', 'AF', '', 'XRA A', ';CLEAR ACCUMULATOR')),
    (43, F('00A2', 'D3F4', '', 'OUT PTOUT', ';OUTPUT START BIT')),
    (44, F('00A4', 'CD8A00', '', 'CALL DLAY2', ';WAIT 1 BIT TIME')),
    (45, C(';30 CLOCKS FOR TIMING BALANCE')),
    (46, F('00A7', 'C3AA00', '', 'JMP $ + 3')),
    (47, F('00AA', 'C3AD00', '', 'JMP $ + 3')),
    (48, F('00AD', 'C3B000', '', 'JMP $ + 3')),
    (49, F('00B0', '79', '', 'MOV A,C', ';GET BYTE')),
]
INTERFACE_1976_05_P26 = rows(INTERFACE_1976_05_P26_LINES, 802, 99.6, 300, 4700)
LIGHT += (page('interface-1976-05-p25.jpg', (0, 0), 59.5, [(b, OS(t)) for b, t in INTERFACE_1976_05_P25])
          + page('interface-1976-05-p26.jpg', (0, 0), 60.6, [(b, OS(t)) for b, t in INTERFACE_1976_05_P26]))

# and three pages of code sheets, the design printed crisply (the scan in black and white), with the guide's slashed
# zero and plain O: all of ASCII 1963's signs.  Each page image cropped to its sheets (hp2000-p<image>.png)
# HP 2000 Contributed Library, vol. 1 (Aug 1976), images 0016-0018: the -ASCII program's code sheets, printed on a
# Teletype whose zero is slashed and O plain (zero written 0).  Page coordinates of the page images.
UP1, UP2 = '@ABCDEFGHIJKLMNOPQRSTUVW', 'XYZ[\\]↑←'
PUNCT = '!"#$%&\'()*+,-./0123456789:;<=>?'
# (their # and $ skipped: the type's small counters fill in on these sheets; the guide's # and Interface's $ serve)
PUNCT = PUNCT.replace('#', X).replace('$', X)
CTRL = '@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]↑←'
def sheet(x0, x1, y0, y1, fmt, chars, first=None):
    return ((x0, x1, y0, y1), ([first] if first else []) + [fmt.format(c) for c in chars])
HP = {
  '0016': [
    sheet(990, 1600, 1040, 2680, 'CTRL {}  W.O. PARITY', CTRL),
    sheet(2030, 2720, 1040, 2680, '{}  W.O. PARITY', PUNCT, ' [SPACE]  W.O. PARITY'),
    sheet(990, 1460, 3035, 4030, '{}  W.O. PARITY', UP1[:19]),          # (the S's line, a speck beside it, left out)
    sheet(990, 1460, 4078, 4275, '{}  W.O. PARITY', UP1[20:]),
    sheet(2030, 2830, 3035, 4275, 'LOWER CASE {}  W.O. PARITY', UP1)],
  '0017': [
    sheet(1240, 1720, 400, 810, '{}  W.O. PARITY', UP2),
    sheet(2280, 3070, 400, 810, 'LOWER CASE {}  W.O. PARITY', UP2),
    sheet(1240, 1800, 1125, 2508, 'CTRL {}  W. PARITY', CTRL[:27]),      # (CTRL ['s line, read short, left out)
    sheet(1240, 1800, 2556, 2760, 'CTRL {}  W. PARITY', CTRL[28:]),
    sheet(2270, 2920, 1125, 2760, '{}  W. PARITY', PUNCT, ' [SPACE]  W. PARITY'),
    sheet(1240, 1620, 3040, 4260, '{}  W. PARITY', UP1),
    sheet(2280, 3030, 3040, 4260, 'LOWER CASE {}  W. PARITY', UP1)],
  '0018': [
    sheet(1000, 1390, 400, 790, '{}  W. PARITY', UP2),
    sheet(2050, 2780, 400, 790, 'LOWER CASE {}  W. PARITY', UP2)],
}
HP_CORNER = {'0016': (950, 1000), '0017': (1200, 360), '0018': (960, 360)}
LIGHT += [b for n, blocks in HP.items() for b in page(f'hp2000-p{n}.png', HP_CORNER[n], 29.2, blocks)]

FACES = {'Teletype': TELETYPE, 'TeletypeFreshRibbon': FRESH, 'TeletypeLight': LIGHT}
