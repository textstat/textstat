from __future__ import annotations

import re
from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei

_VOWELS = "aàâæeèéêëiîïoôœuùûüy"
_count_nuclei = count_nuclei("[iuy]?é|[iu]?[ïë]|[aàâæeèêiîoôœuùûüy]+")


def count_syllables(word: str) -> int:
    """Count the syllables in a lowercase French word.

    A final -e or -es is silent. The silent -ent of verbs is spelled like the -ent of
    other words (e.g. "ils parlent", "souvent"), and is always counted.
    """
    # The "u" isn't pronounced in "que" and "guerre"
    word = re.sub("(?<=q)u|(?<=g)u(?=[eéèêiîy])", "", word)
    # "voyage" is pronounced as "voi-iage"
    word = re.sub(f"(?<=[{_VOWELS}])y(?=[{_VOWELS}])", "-", word)

    without_silent_e = re.sub("es?$", "", word)
    if re.search(f"[{_VOWELS}]", without_silent_e):
        word = without_silent_e

    # Only the last part of an elision has a vowel, such as "l'eau"
    return _count_nuclei(word)


class Word(core.Word):
    """A French word.

    Attributes:
        syllable_counter: Counts groups of vowels, without a silent final "e".
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(count_syllables)
