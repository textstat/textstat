from __future__ import annotations

from textstat import core
from textstat.citation import BookSource, citeable
from textstat.formula import formula
from textstat.nl.sentence import Sentence
from textstat.nl.word import Word


class Text(core.mixins.Lix, core.Text):
    """A Dutch text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Douma, W. H."],
        title="De leesbaarheid van landbouwbladen: een onderzoek naar en een "
        "toepassing van leesbaarheidsformules",
        year=1960,
        language="nl",
        source=BookSource(publisher="Landbouwhogeschool Wageningen"),
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch reading ease with Douma's coefficients for Dutch.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            206.84
            - 0.93 * self.avg("words", per="sentences")
            - 77 * self.avg("syllables", per="words")
        )
