from textstat import core
from textstat.nl.word import Word


class Sentence(core.Sentence):
    """A Dutch sentence."""

    word_class = Word

    abbreviations = frozenset(
        "dhr mevr mw dr drs mr prof ir ing st d.w.z o.a m.a.w t.o.v i.v.m bijv bv vgl ca resp incl excl".split()
    )
    final_abbreviations = frozenset("enz etc e.d jr".split())
    numeric_abbreviations = frozenset(
        "nr blz p jan feb mrt apr jun jul aug sep sept okt nov dec".split()
    )
