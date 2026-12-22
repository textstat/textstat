from __future__ import annotations

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.formula import formula
from textstat.ru.sentence import Sentence
from textstat.ru.word import Word


class Text(core.mixins.Lix, core.Text):
    """A Russian text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Oborneva, I. V."],
        title="Математическая модель оценки учебных текстов",
        year=2005,
        language="ru",
        source=JournalSource(
            name="Материалы XV Международной конференции-выставки «Информационные "
            "технологии в образовании» (ИТО-2005)",
            pages="307-308",
        ),
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch reading ease with Oborneva's coefficients for Russian.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            206.835
            - 1.3 * self.avg("words", per="sentences")
            - 60.1 * self.avg("syllables", per="words")
        )
