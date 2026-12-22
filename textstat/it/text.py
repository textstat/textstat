from __future__ import annotations

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.formula import formula
from textstat.it.sentence import Sentence
from textstat.it.word import Word


class Text(core.mixins.Lix, core.Text):
    """An Italian text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Franchina, Valerio", "Vacca, Roberto"],
        title="Adaptation of Flesh readability index on a bilingual text written by "
        "the same author both in Italian and English languages",
        year=1986,
        source=JournalSource(name="Linguaggi", volume=3, pages="47-49"),
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch-Vacca formula.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            217
            - 1.3 * self.avg("words", per="sentences")
            - 60 * self.avg("syllables", per="words")
        )

    @citeable(
        authors=["Lucisano, Pietro", "Piemontese, Maria Emanuela"],
        title="GULPEASE: una formula per la predizione della difficoltà dei testi in "
        "lingua italiana",
        year=1988,
        language="it",
        source=JournalSource(
            name="Scuola e città", volume=39, issue=3, pages="110-124"
        ),
    )
    @formula
    def gulpease_index(self) -> float:
        """Calculate the Gulpease index.

        Returns a score from 0-100, where higher scores indicate easier readability.
        Readers with a primary school education find texts below 80 difficult.
        """
        return (
            89
            + 300 * self.avg("sentences", per="words")
            - 10 * self.avg("letters", per="words")
        )
