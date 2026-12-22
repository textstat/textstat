from textstat import core
from textstat.fr.word import Word


class Sentence(core.Sentence):
    """A French sentence."""

    word_class = Word

    abbreviations = frozenset(
        "m mm mme mlle dr pr me st ste cf c.-à-d p.ex ex env".split()
    )
    final_abbreviations = frozenset("etc jr cie".split())
    numeric_abbreviations = frozenset(
        "n no p pp art chap vol fig janv févr avr juil sept oct nov déc".split()
    )
