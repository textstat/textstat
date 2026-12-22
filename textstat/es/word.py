from __future__ import annotations

import re
from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei

# A strong vowel (a, e, o) with the weak vowels (i, u) around it is one syllable.
# A weak vowel with an accent is separate from the strong vowels around it.
_NUCLEUS = "[iuü]*[aeoáéó](?:[iuü]|y(?![aeiouáéíóú]))?|[uü]?í|i?ú|[iuüy]+"

_count_nuclei = count_nuclei(_NUCLEUS)


def count_syllables(word: str) -> int:
    """Count the syllables in a lowercase Spanish word."""
    word = word.replace("qu", "q")  # The "u" is silent
    # At the start of a syllable, "y" is a consonant
    return _count_nuclei(re.sub("y(?=[aeiouáéíóú])", "-", word))


class Word(core.Word):
    """A Spanish word.

    Attributes:
        syllable_counter: Counts vowels, diphthongs and triphthongs.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(count_syllables)
