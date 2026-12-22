from __future__ import annotations

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.formula import formula
from textstat.fr.sentence import Sentence
from textstat.fr.word import Word


class Text(core.mixins.Lix, core.Text):
    """A French text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Kandel, Lilian", "Moles, Abraham"],
        title="Application de l'indice de Flesch à la langue française",
        year=1958,
        language="fr",
        source=JournalSource(
            name="Cahiers Études de Radio-Télévision", volume=19, pages="253-274"
        ),
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch reading ease with Kandel and Moles' coefficients.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            207
            - 1.015 * self.avg("words", per="sentences")
            - 73.6 * self.avg("syllables", per="words")
        )
