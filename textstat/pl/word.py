from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei


class Word(core.Word):
    """A Polish word.

    Attributes:
        syllable_counter: Counts vowels. An "i" before another vowel only softens
            the consonant.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(
        count_nuclei("(?<!n)au|eu|i(?![aąeęoóu])|[aąeęoóuy]")
    )
