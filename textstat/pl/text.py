from __future__ import annotations

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.formula import formula
from textstat.pl.sentence import Sentence
from textstat.pl.word import Word


class Text(core.mixins.Lix, core.Text):
    """A Polish text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=[
            "Broda, Bartosz",
            "Nitoń, Bartłomiej",
            "Gruszczyński, Włodzimierz",
            "Ogrodniczuk, Maciej",
        ],
        title="Measuring Readability of Polish Texts: Baseline Experiments",
        year=2014,
        source=JournalSource(
            name="Proceedings of the Ninth International Conference on Language "
            "Resources and Evaluation (LREC 2014)",
            pages="573-580",
        ),
    )
    @formula
    def gunning_fog(self) -> float:
        """Calculate the Gunning fog index for Polish.

        Returns the years of education required to understand the text. Words are
        longer in Polish, so complex words have more than three syllables.
        """
        complex_words = self.filter(Word.syllables > 3)
        return 0.4 * (
            self.avg("words", per="sentences")
            + 100 * len(complex_words) / len(self.words)
        )
