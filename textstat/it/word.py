from __future__ import annotations

import re
from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei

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
