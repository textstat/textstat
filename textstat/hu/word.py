from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter, count_nuclei


class Word(core.Word):
    """A Hungarian word.

    Attributes:
        syllable_counter: Counts vowels.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(
        count_nuclei("[aáeéiíoóöőuúüű]")
    )
