"""Dutch text statistics and readability formulas."""

from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.citation import BookSource, citeable
from textstat.core.syllables import SyllableCounter, count_nuclei
from textstat.formula import formula

__all__ = ["Sentence", "Text", "Word"]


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


class Sentence(core.Sentence):
    """A Dutch sentence."""

    word_class = Word

    abbreviations = frozenset(
        "dhr mevr mw dr drs mr prof ir ing st d.w.z o.a m.a.w t.o.v i.v.m bijv bv vgl ca resp incl excl".split()
    )
    final_abbreviations = frozenset("enz etc e.d jr".split())
    numeric_abbreviations = frozenset(
        "nr blz p jan feb mrt apr jun jul aug sep sept okt nov dec".split()
    )


class Text(core.mixins.Lix, core.Text):
    """A Dutch text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Douma, W. H."],
        title="De leesbaarheid van landbouwbladen: een onderzoek naar en een "
        "toepassing van leesbaarheidsformules",
        year=1960,
        language="nl",
        source=BookSource(publisher="Landbouwhogeschool Wageningen"),
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch reading ease with Douma's coefficients for Dutch.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            206.84
            - 0.93 * self.avg("words", per="sentences")
            - 77 * self.avg("syllables", per="words")
        )
