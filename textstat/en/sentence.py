from textstat import core
from textstat.en import mixins
from textstat.en.word import Word


class Sentence(core.Sentence, mixins.Span):
    """An English sentence."""

    word_class = Word

    abbreviations = frozenset(
        """
        mr mrs ms mx dr prof rev hon st fr sr capt cpt col gen lt sgt cmdr maj adm
        gov sen rep pres supt messrs mme mlle vs v cf e.g i.e eg ie viz al
        """.split()
    )
    final_abbreviations = frozenset(
        """
        etc inc ltd co corp llc jr sr bros dept est approx assn ave blvd rd
        mon tue tues wed thu thur thurs fri ph.d b.a m.a b.sc m.sc
        """.split()
    )
    numeric_abbreviations = frozenset(
        """
        no nos p pp vol vols ch chap sec fig figs eq art ed ex
        jan feb mar apr jun jul aug sep sept oct nov dec c ca
        """.split()
    )
