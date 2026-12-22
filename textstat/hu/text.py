from __future__ import annotations

from textstat import core
from textstat.formula import formula
from textstat.hu.sentence import Sentence
from textstat.hu.word import Word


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
