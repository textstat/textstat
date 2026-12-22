from __future__ import annotations

from textstat import core
from textstat.ar.sentence import Sentence
from textstat.ar.word import Word
from textstat.citation import JournalSource, citeable
from textstat.formula import formula


class Text(core.Text):
    """An Arabic text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["El-Haj, Mahmoud", "Rayson, Paul"],
        title="OSMAN - A Novel Arabic Readability Metric",
        year=2016,
        source=JournalSource(
            name="Proceedings of the Tenth International Conference on Language "
            "Resources and Evaluation (LREC 2016)",
            pages="250-255",
        ),
    )
    @formula
    def osman(self) -> float:
        """Calculate OSMAN (Open Source Metric for Measuring Arabic Narratives).

        An adaptation of the Flesch reading ease and Gunning fog. Higher scores
        indicate easier readability.

        The authors recommend adding diacritics to the text first, because they are
        needed to count syllables.
        """
        long_words = self.filter(Word.length > 5)
        complex_words = self.filter(Word.is_complex)
        faseeh_words = self.filter(Word.is_faseeh)

        return (
            200.791
            - 1.015 * self.avg("words", per="sentences")
            - 24.181
            * (
                len(long_words)
                + self.syllables
                + len(complex_words)
                + len(faseeh_words)
            )
            / len(self.words)
        )
