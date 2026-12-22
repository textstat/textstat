"""Arabic text statistics and readability formulas."""

from __future__ import annotations

import re
from typing import ClassVar

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.core.syllables import SyllableCounter
from textstat.formula import formula
from textstat.properties import filterableproperty

__all__ = ["Sentence", "Text", "Word"]

_VOWEL = "[\u064e\u064f\u0650]"  # fatha, damma, kasra
_LONG_VOWEL = f"{_VOWEL}[\u0627\u0648\u064a]"  # followed by alef, waw, yaa
_STRESS = "[\u064b\u064c\u064d\u0651]"  # tanween, shadda

# hamza (on yaa, on its own, on waw), thal, dhaa, and endings waw alef, waw noon
_FASEEH = re.compile("[\u0626\u0621\u0624\u0630\u0638]|\u0648[\u0627\u0646]$")


def count_syllables(word: str) -> int:
    """Count the syllables in an Arabic word, as OSMAN does.

    Short vowels count once, and long vowels and stressed letters count twice. If a
    word has no diacritics, this counts its letters other than alef instead, which is a
    rough estimate.
    """
    long = len(re.findall(_LONG_VOWEL, word))
    short = len(re.findall(_VOWEL, word)) - long
    stress = len(re.findall(_STRESS, word))

    if not (long or short):
        short = len(re.sub("[^\\w]|[\u0627\u0649\u064b-\u065f]", "", word))

    return max(1, short + 2 * (long + stress))


class Word(core.Word):
    """An Arabic word.

    Attributes:
        syllable_counter: Counts syllables from diacritics, as OSMAN does.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(count_syllables)

    @filterableproperty
    def is_complex(self) -> bool:
        """Whether the word has more than four syllables."""
        return self.syllables > 4

    @filterableproperty
    def is_faseeh(self) -> bool:
        """Whether a complex word has letters that informal Arabic often omits."""
        without_diacritics = "".join(self.letters)
        return self.is_complex and bool(_FASEEH.search(without_diacritics))


class Sentence(core.Sentence):
    """An Arabic sentence."""

    word_class = Word


class Text(core.Text):
    """An Arabic text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["El-Haj, Mahmoud", "Rayson, Paul"],
        title="OSMAN - A Novel Arabic Readability Metric",
        year=2016,
        source=JournalSource(
            name="Proceedings of the Tenth International Conference on Language "
            "Resources and Evaluation (LREC 2016)",
            pages="250-255",
        ),
    )
    @formula
    def osman(self) -> float:
        """Calculate OSMAN (Open Source Metric for Measuring Arabic Narratives).

        An adaptation of the Flesch reading ease and Gunning fog. Higher scores
        indicate easier readability.

        The authors recommend adding diacritics to the text first, because they are
        needed to count syllables.
        """
        long_words = self.filter(Word.length > 5)
        complex_words = self.filter(Word.is_complex)
        faseeh_words = self.filter(Word.is_faseeh)

        return (
            200.791
            - 1.015 * self.avg("words", per="sentences")
            - 24.181
            * (
                len(long_words)
                + self.syllables
                + len(complex_words)
                + len(faseeh_words)
            )
            / len(self.words)
        )
