from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei


class Word(core.Word):
    """A German word.

    Attributes:
        syllable_counter: Counts vowels and diphthongs.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(
        count_nuclei("aa|ai|au|äu|ay|ee|ei|eu|ey|ie|oo|ou|(?<!q)u|[aeioyäöü]")
    )
