from textstat import core
from textstat.hu.word import Word


class Sentence(core.Sentence):
    """A Hungarian sentence."""

    word_class = Word

    abbreviations = frozenset("dr ifj id özv prof pl ún ill vö kb".split())
    final_abbreviations = frozenset("stb u.i".split())
    numeric_abbreviations = frozenset(
        "sz u jan febr márc ápr jún júl aug szept okt nov dec".split()
    )
    ordinal_periods = True
