"""What the screenshots say, line by line.  Italic between underscores; ’ is the apostrophe."""
PAGES = {
    1: """\
The volume of comment bestowed elsewhere upon this
face dispenses the entry here from everything but a sum-
mary description. The design itself may reasonably be
taken as familiar even to the non-technical reader. The
following paragraphs are set in the type as it was ori-
ginally cut and in the size employed for _The Times_ leading
articles. The idea of designing a face to correspond with""",
    2: """\
It is obvious from the matter set in single column above
that the design is narrow and therefore economical. The
Times New Roman was freed from control in 1933 but
took its place at Cambridge in the previous year when it
was used for the composition of a special number of the
_Monotype Recorder_ devoted to the design. It has justified
itself as the most acceptable of all contemporary faces for
the composition of large standard texts, e.g. of the _Statutes_
_and Ordinances of the University of Cambridge_, which con-
tains over 400,000 words. The criteria of choice which
resulted in the final selection of this face for the _Statutes_
_and Ordinances_ were to some extent new. Since 1939 it""",
    3: """\
has been necessary for books to be accommodated to the
cramped spatial dimensions that had been common to
newspapers since the seventeenth century. Hence, the face
under consideration, designed as it had been for a news-
paper, was found peculiarly appropriate for the extensive
post-war manuscript, whose pages and price needed to
be kept down. As the economic utility of The Times type
exceeded (and exceeds) that of any substitute, it could
hardly be resisted by the majority to whom consistently
rising costs were a serious consideration. It is safe to say
that The Times New Roman will bear the main burden of
composition until prices drop. The face is already the
most successful, in Britain and in Europe, of all those
cut in recent years by any typefounding or composing
machine company. Despite its humble origin as a mere""",
    4: """\
Top American appreciation has been given to it by its use
from 1942 for the text of _Collier’s Magazine_, the _Woman’s_
_Home Companion_ and the _American Magazine_. In June
1953 it was adopted for the _Sun-Times_, the Chicago daily
newspaper. If any face can be described as of the twentieth
century it is that under consideration. The design has also
been adopted for use in conditions which differ from those
of newspaper printing. A wide version, more suited to
longer lines, is here before the reader’s eye. A semi-bold
version of the face was originally cut in 7-point for a
Bible printed at Cambridge in 1936, and this has proved
particularly useful in dictionaries, time-tables and the like.
Morris would have denounced the heresy of the original
cutting immediately. As a new face it should, by the grace
of God and the art of man, have been broad and open,
generous and ample; instead, by the vice of Mammon""",
    5: """\
judgement of letters and lettering was that of an intolerant
medievalist, and an admirer of the colour and decoration
of the manuscripts written in the thirteenth and four-
teenth centuries and the woodcut books of the fifteenth.
He did not know as much about printed books as he
knew about manuscripts, or as much about lettering as
he knew about decoration. Not that his knowledge of
either was second-hand; he was no preacher who could,
or would, not practise. Yet as a decorator he never seized
the significance of printing as a means by which decoration
could be disseminated among the widest public. Morris,
who understood much, never understood that the great
Bibles written in the eighth century were the efforts of
missionaries. It did not occur to him that the monks
of Corbie, St Gall and Tours would as willingly have set""",
}


def words(line):
    """[(word, italic)] with the underscores resolved; punctuation stays in the word"""
    out = []; it = False
    for w in line.split(' '):
        chars = []; flags = []
        for c in w:
            if c == '_': it = not it; continue
            chars.append(c); flags.append(it)
        if chars: out.append((''.join(chars), flags))
    return out
