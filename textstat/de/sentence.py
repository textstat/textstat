from textstat import core
from textstat.de.word import Word


class Sentence(core.Sentence):
    """A German sentence."""

    word_class = Word

    abbreviations = frozenset(
        "dr prof hr fr frl st bzw z z.b d.h u.a v.a i.d.r s.o s.u o.ä vgl ca sog evtl ggf inkl zzgl".split()
    )
    final_abbreviations = frozenset("usw etc u.s.w usf jr co".split())
    numeric_abbreviations = frozenset(
        "nr s bd abb kap jan feb mär apr jun jul aug sep sept okt nov dez".split()
    )
    ordinal_periods = True
