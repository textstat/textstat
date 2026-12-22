from textstat import core
from textstat.it.word import Word


class Sentence(core.Sentence):
    """An Italian sentence."""

    word_class = Word

    abbreviations = frozenset("sig sigg dott prof avv ing on s ss es cfr ca".split())
    final_abbreviations = frozenset("ecc etc".split())
    numeric_abbreviations = frozenset(
        "n nr p pp pag art cap vol fig gen feb mar apr mag giu lug ago set ott nov dic".split()
    )
