from textstat import core
from textstat.pl.word import Word


class Sentence(core.Sentence):
    """A Polish sentence."""

    word_class = Word

    abbreviations = frozenset(
        "dr prof mgr inż św ks płk gen np m.in tzn tzw ok ul al".split()
    )
    final_abbreviations = frozenset("itd itp etc r w".split())
    numeric_abbreviations = frozenset("nr str s poz art ust rys tab".split())
    ordinal_periods = True
