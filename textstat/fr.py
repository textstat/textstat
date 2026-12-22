"""French text statistics and readability formulas."""

from __future__ import annotations

import re
from typing import ClassVar

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.core.syllables import SyllableCounter, count_nuclei
from textstat.formula import formula

__all__ = ["Sentence", "Text", "Word"]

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


class Sentence(core.Sentence):
    """A French sentence."""

    word_class = Word

    abbreviations = frozenset(
        "m mm mme mlle dr pr me st ste cf c.-à-d p.ex ex env".split()
    )
    final_abbreviations = frozenset("etc jr cie".split())
    numeric_abbreviations = frozenset(
        "n no p pp art chap vol fig janv févr avr juil sept oct nov déc".split()
    )


class Text(core.mixins.Lix, core.Text):
    """A French text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Kandel, Lilian", "Moles, Abraham"],
        title="Application de l'indice de Flesch à la langue française",
        year=1958,
        language="fr",
        source=JournalSource(
            name="Cahiers Études de Radio-Télévision", volume=19, pages="253-274"
        ),
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch reading ease with Kandel and Moles' coefficients.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            207
            - 1.015 * self.avg("words", per="sentences")
            - 73.6 * self.avg("syllables", per="words")
        )
