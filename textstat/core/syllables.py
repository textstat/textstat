"""Building blocks for the syllable counters of languages."""

from __future__ import annotations

import re
from collections.abc import Callable


def count_nuclei(pattern: str) -> Callable[[str], int]:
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
