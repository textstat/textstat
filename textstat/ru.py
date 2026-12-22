"""Russian text statistics and readability formulas."""

from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.core.syllables import SyllableCounter, count_nuclei
from textstat.formula import formula

__all__ = ["Sentence", "Text", "Word"]


class Word(core.Word):
    """A Russian word.

    Attributes:
        syllable_counter: Counts vowels.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(
        count_nuclei("[аеёиоуыэюя]")
    )


class Sentence(core.Sentence):
    """A Russian sentence."""

    word_class = Word

    abbreviations = frozenset("г-н г-жа им проф акад св т.е т.к т.н см ср напр".split())
    final_abbreviations = frozenset("т.д т.п др пр гг".split())
    numeric_abbreviations = frozenset(
        "г стр с рис табл п гл ул д кв тыс млн млрд руб янв февр апр авг сент окт нояб дек".split()
    )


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
