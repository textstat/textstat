from textstat import core
from textstat.ar.word import Word


class Sentence(core.Sentence):
    """An Arabic sentence."""

    word_class = Word
