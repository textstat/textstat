"""Polish text statistics and readability formulas."""

from __future__ import annotations

from typing import ClassVar

from textstat import core
from textstat.citation import JournalSource, citeable
from textstat.core.syllables import SyllableCounter, count_nuclei
from textstat.formula import formula

__all__ = ["Sentence", "Text", "Word"]


class Word(core.Word):
    """A Polish word.

    Attributes:
        syllable_counter: Counts vowels. An "i" before another vowel only softens
            the consonant.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(
        count_nuclei("(?<!n)au|eu|i(?![aąeęoóu])|[aąeęoóuy]")
    )


class Sentence(core.Sentence):
    """A Polish sentence."""

    word_class = Word

    abbreviations = frozenset(
        "dr prof mgr inż św ks płk gen np m.in tzn tzw ok ul al".split()
    )
    final_abbreviations = frozenset("itd itp etc r w".split())
    numeric_abbreviations = frozenset("nr str s poz art ust rys tab".split())
    ordinal_periods = True


class Text(core.mixins.Lix, core.Text):
    """A Polish text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=[
            "Broda, Bartosz",
            "Nitoń, Bartłomiej",
            "Gruszczyński, Włodzimierz",
            "Ogrodniczuk, Maciej",
        ],
        title="Measuring Readability of Polish Texts: Baseline Experiments",
        year=2014,
        source=JournalSource(
            name="Proceedings of the Ninth International Conference on Language "
            "Resources and Evaluation (LREC 2014)",
            pages="573-580",
        ),
    )
    @formula
    def gunning_fog(self) -> float:
        """Calculate the Gunning fog index for Polish.

        Returns the years of education required to understand the text. Words are
        longer in Polish, so complex words have more than three syllables.
        """
        complex_words = self.filter(Word.syllables > 3)
        return 0.4 * (
            self.avg("words", per="sentences")
            + 100 * len(complex_words) / len(self.words)
        )
