from __future__ import annotations

import re

from textstat import core
from textstat.core.syllables import count_nuclei
from textstat.core.wordlist import load_words
from textstat.properties import filterableproperty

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

    syllable_counter = staticmethod(count_syllables)

    @filterableproperty
    def is_difficult(self) -> bool:
        """Whether the word is not one of the 20,000 most common Spanish words.

        Numbers are not difficult.
        """
        word = self.text.lower()
        return not (
            re.search(r"\d", word)
            or word in load_words("textstat.es.resources", "easy_words.txt")
        )
