"""Hungarian text statistics and readability formulas."""

from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei
from textstat.formula import formula

__all__ = ["Sentence", "Text", "Word"]


class Word(core.Word):
    """A Hungarian word.

    Attributes:
        syllable_counter: Counts vowels.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(
        count_nuclei("[aáeéiíoóöőuúüű]")
    )


class Sentence(core.Sentence):
    """A Hungarian sentence."""

    word_class = Word

    abbreviations = frozenset("dr ifj id özv prof pl ún ill vö kb".split())
    final_abbreviations = frozenset("stb u.i".split())
    numeric_abbreviations = frozenset(
        "sz u jan febr márc ápr jún júl aug szept okt nov dec".split()
    )
    ordinal_periods = True


class Text(core.mixins.Lix, core.Text):
    """A Hungarian text."""

    sentence_class = Sentence
    word_class = Word

    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch reading ease with coefficients for Hungarian.

        Returns a score from 0-100, where higher scores indicate easier readability.

        The coefficients come from earlier versions of textstat. Their source is not
        known, so this can't be cited.
        """
        return (
            206.835
            - 1.015 * self.avg("words", per="sentences")
            - 58.5 * self.avg("syllables", per="words")
        )

    @formula
    def gunning_fog(self) -> float:
        """Calculate the Gunning fog index for Hungarian.

        Returns the years of education required to understand the text. Words are
        longer in Hungarian, so complex words have five or more syllables.

        The number of syllables comes from earlier versions of textstat. Its source is
        not known, so this can't be cited.
        """
        complex_words = self.filter(Word.syllables >= 5)
        return 0.4 * (
            self.avg("words", per="sentences")
            + 100 * len(complex_words) / len(self.words)
        )
