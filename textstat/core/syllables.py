"""Building blocks for the syllable counters of languages."""

from __future__ import annotations

import re
from typing import Protocol


class SyllableCounter(Protocol):  # pragma: no cover
    """What `Word.syllable_counter` can be: any function of a string that gives an int."""

    def __call__(self, word: str, /) -> int: ...


def count_nuclei(pattern: str) -> SyllableCounter:
    """Make a syllable counter from a pattern that matches one syllable nucleus.

    A nucleus is the vowel or diphthong at the centre of a syllable. For a language
    that is spelled the way it is spoken, counting them is enough. Every word has at
    least one syllable.

    Examples:
        >>> count = count_nuclei("ai|[aeiou]")
        >>> count("kaikea")
        3
    """
    nucleus = re.compile(pattern)

    def count(word: str) -> int:
        return max(1, len(nucleus.findall(word)))

    return count
