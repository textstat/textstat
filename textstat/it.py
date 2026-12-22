"""Italian text statistics and readability formulas."""

from __future__ import annotations

import re
from typing import ClassVar

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.core.syllables import SyllableCounter, count_nuclei
from textstat.formula import formula

__all__ = ["Sentence", "Text", "Word"]


_count_nuclei = count_nuclei("[iu]*[aeoàèéòó][iu]?|[iu]?[ìíùú]|[iu]+")


def count_syllables(word: str) -> int:
    """Count the syllables in a lowercase Italian word.

    "i" and "u" are separate syllables if they are stressed, but the stress isn't
    always written. Only short words such as "mio" and "due" are recognised.
    """
    if re.fullmatch("[^aeiou]*(?<![cgq])[iu][aeo]", word):
        return 2

    # The "u" is part of the consonant in "questo"
    return _count_nuclei(word.replace("qu", "q"))


class Word(core.Word):
    """An Italian word.

    Attributes:
        syllable_counter: Counts vowels and diphthongs.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(count_syllables)


class Sentence(core.Sentence):
    """An Italian sentence."""

    word_class = Word

    abbreviations = frozenset("sig sigg dott prof avv ing on s ss es cfr ca".split())
    final_abbreviations = frozenset("ecc etc".split())
    numeric_abbreviations = frozenset(
        "n nr p pp pag art cap vol fig gen feb mar apr mag giu lug ago set ott nov dic".split()
    )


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
