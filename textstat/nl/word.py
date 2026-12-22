from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei


class Word(core.Word):
    """A Dutch word.

    Attributes:
        syllable_counter: Counts vowels and diphthongs.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(
        count_nuclei(
            "aai|ooi|oei|eeu|ieu|aa|ee|oo|uu|au|ou|ei|ij|ui|eu|oe|ie|(?<!q)u|[aeioyëïöüéèê]"
        )
    )
