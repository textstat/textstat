from __future__ import annotations

import warnings
from collections import Counter
from importlib import resources
from math import ceil, floor, sqrt
from typing import TYPE_CHECKING, Self

from textstat import core
from textstat.citation import citeable
from textstat.citation.metadata import BookSource, JournalSource
from textstat.en import mixins
from textstat.en.sentence import Sentence
from textstat.en.word import Word
from textstat.formula import formula

if TYPE_CHECKING:  # pragma: no cover
    from textstat.properties import textproperty


class Text(mixins.Span, core.mixins.Lix, core.Text):
    """English Text class with readability formulas and text statistics.

    Extends the core Text class with English-specific readability formulas
    and analysis methods. Provides various standardized readability scores
    used in education and publishing.

    Attributes:
        sentence_class: The Sentence class to use (English version).
        word_class: The Word class to use (English version).
    """

    sentence_class = Sentence
    word_class = Word

    if TYPE_CHECKING:  # pragma: no cover
        # The sentences of `sentence_class`, for type checkers
        @textproperty
        def sentences(self) -> list[Sentence]: ...  # ty: ignore[incompatible-attribute-override]

    @classmethod
    def from_example(cls) -> Self:
        """Load an example, to try textstat without a text of your own.

        It is the start of Alice's Adventures in Wonderland, by Lewis Carroll.

        Examples:
            >>> Text.from_example().flesch_reading_ease()
        """
        file = resources.files("textstat.en.resources").joinpath("example.txt")
        return cls(file.read_text(encoding="utf-8"))

    @citeable(
        authors=["Flesch, R."],
        title="A new readability yardstick",
        year=1948,
        source=JournalSource(
            name="Journal of Applied Psychology", volume=32, issue=3, pages="221-233"
        ),
        doi="10.1037/h0057532",
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate Flesch Reading Ease score.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            206.835
            - (1.015 * self.avg("words", per="sentences"))
            - (84.6 * self.avg("syllables", per="words"))
        )

    @citeable(
        authors=["Kincaid, J.P.", "Fishburne, R.P.", "Rogers, R.L.", "Chissom, B.S."],
        title="Derivation of New Readability Formulas (Automated Readability Index, Fog "
        "Count and Flesch Reading Ease Formula) for Navy Enlisted Personnel",
        year=1975,
        source=BookSource(publisher="Naval Technical Training Command"),
        doi="10.21236/ADA006655",
    )
    @formula
    def flesch_kincaid_grade(self) -> float:
        """Calculate Flesch-Kincaid Grade Level.

        Returns the US grade level required to understand the text.
        """
        return (
            (0.39 * self.avg("words", per="sentences"))
            + (11.8 * self.avg("syllables", per="words"))
            - 15.59
        )

    @citeable(
        authors=["Mc Laughlin, G.H."],
        title="SMOG Grading-a New Readability Formula",
        year=1969,
        source=JournalSource(
            name="Journal of Reading", volume=12, issue=8, pages="639-646"
        ),
    )
    @formula
    def smog(self) -> float:
        """Calculate SMOG (Simple Measure of Gobbledygook).

        Returns the years of education required to understand the text, with the
        exact regression equation. `smog_grade` uses the simplified equation.

        McLaughlin samples 30 sentences to limit the work of counting by hand. Here,
        all sentences of the text are used.
        """
        self.__warn_about_smog()
        return self.__smog()

    @citeable(
        authors=["Mc Laughlin, G.H."],
        title="SMOG Grading-a New Readability Formula",
        year=1969,
        source=JournalSource(
            name="Journal of Reading", volume=12, issue=8, pages="639-646"
        ),
    )
    @formula
    def smog_grade(self) -> float:
        """Calculate SMOG with the simplified equation.

        Returns the years of education required to understand the text. This is the
        equation to use by hand, and `smog` is more precise.
        """
        self.__warn_about_smog()
        return sqrt(30 * self.avg("polysyllables", per="sentences")) + 3

    def __smog(self) -> float:
        return 1.0430 * sqrt(30 * self.avg("polysyllables", per="sentences")) + 3.1291

    def __warn_about_smog(self) -> None:
        if len(self.sentences) < 30:
            warnings.warn(
                "SMOG was normed on samples of 30 sentences. The score of a text "
                "with fewer sentences is not statistically valid.",
                # Skip the decorators, to point to the code that called the formula
                stacklevel=5,
            )

    @citeable(
        authors=["Coleman, M.", "Liau, T.L."],
        title="A computer readability formula designed for machine scoring",
        year=1975,
        source=JournalSource(
            name="Journal of Applied Psychology", volume=60, issue=2, pages="283-284"
        ),
        doi="10.1037/h0076540",
    )
    @formula
    def coleman_liau_index(self) -> float:
        """Calculate Coleman-Liau Index.

        Returns the US grade level required to understand the text.
        """
        return (
            (0.0588 * (self.avg("letters", per="words") * 100))
            - (0.296 * (self.avg("sentences", per="words") * 100))
            - 15.8
        )

    @citeable(
        authors=["Senter, R.J.", "Smith, E.A."],
        title="Automated readability index",
        year=1967,
        source=BookSource(publisher="Aerospace Medical Research Laboratories"),
    )
    @formula
    def automated_readability_index(self) -> float:
        """Calculate Automated Readability Index (ARI).

        Returns the US grade level required to understand the text.
        """
        return (
            4.71 * self.avg("characters", per="words")
            + 0.5 * self.avg("words", per="sentences")
            - 21.43
        )

    @citeable(
        authors=["Klare, George R."],
        title="Assessing Readability",
        year=1974,
        source=JournalSource(
            name="Reading Research Quarterly", volume=10, issue=1, pages="62-102"
        ),
        doi="10.2307/747086",
    )
    @formula
    def linsear_write_formula(self) -> float:
        """Calculate the Linsear Write formula.

        Returns the US grade level required to understand the text. Only the first
        100 words count, as the formula specifies.
        """
        words = self.words[:100]
        sentences = words_counted = 0
        for sentence in self.sentences:
            if words_counted >= len(words):
                break
            sentences += 1
            words_counted += sentence.length

        points = sum(3 if word.syllables >= 3 else 1 for word in words)
        score = points / sentences

        return score / 2 if score > 20 else (score - 2) / 2

    @citeable(
        authors=["Dale, Edgar", "Chall, Jeanne Sternlicht"],
        title="A Formula for Predicting Readability: Instructions",
        year=1948,
        source=JournalSource(
            name="Educational Research Bulletin", volume=27, issue=2, pages="37-54"
        ),
    )
    @formula
    def dale_chall_readability_score(self) -> float:
        """Calculate the original Dale-Chall readability score (1948).

        A score of 4.9 or lower is for US grade 4 and below, and 10 or higher is for
        college graduates. See `Word.is_difficult` for which words are difficult.
        """
        difficult = 100 * self.avg("difficult_words", per="words")
        score = 0.1579 * difficult + 0.0496 * self.avg("words", per="sentences")

        return score + 3.6365 if difficult > 5 else score

    @citeable(
        authors=["Chall, Jeanne Sternlicht", "Dale, Edgar"],
        title="Readability Revisited: The New Dale-Chall Readability Formula",
        year=1995,
        source=BookSource(publisher="Brookline Books", isbn="1571290087"),
    )
    @formula
    def new_dale_chall_readability_score(self) -> float:
        """Calculate the new Dale-Chall readability score (1995).

        Returns a cloze score. Unlike the original, a higher score is an easier text.
        Not verified: this uses the list and rules of 1948. The book of 1995 may have
        others. See `Word.is_difficult` for which words are difficult.
        """
        return (
            64
            - 95 * self.avg("difficult_words", per="words")
            - 0.69 * self.avg("words", per="sentences")
        )

    @citeable(
        authors=["Gunning, R."],
        title="Technique of clear writing",
        year=1952,
        source=BookSource(publisher="McGraw-Hill"),
    )
    @formula
    def gunning_fog(self) -> float:
        """Calculate Gunning Fog Index.

        Returns the years of education required to understand the text. See
        `Word.is_complex` for which words are complex.
        """
        return 0.4 * (
            self.avg("words", per="sentences")
            + 100 * self.avg("complex_words", per="words")
        )

    @citeable(
        authors=["Spache, George"],
        title="A New Readability Formula for Primary-Grade Reading Materials",
        year=1953,
        source=JournalSource(
            name="The Elementary School Journal", volume=53, issue=7, pages="410-413"
        ),
        doi="10.1086/458513",
    )
    @formula
    def spache_readability(self) -> float:
        """Calculate the Spache readability score.

        Returns the US grade level required to understand the text. Best for texts
        up to grade 4.

        Not verified: this is the published equation, but how words are counted is not
        checked with Spache's paper. Repeated words count as one difficult word. See
        `Word.is_spache_difficult` for which words are difficult.
        """
        difficult = {
            word.text.lower() for word in self.filter(Word.is_spache_difficult)
        }
        return (
            0.141 * self.avg("words", per="sentences")
            + 8.6 * len(difficult) / len(self.words)
            + 0.839
        )

    @citeable(
        authors=["McAlpine, Rachel"],
        title="Global English for Global Business",
        year=1997,
        source=BookSource(publisher="Longman"),
    )
    @formula
    def mcalpine_eflaw(self) -> float:
        """Calculate the McAlpine EFLAW score.

        How difficult a text is for people who learn English as a foreign language.
        20 or lower is very easy to understand, and 30 or higher is very confusing.
        """
        return self.avg("words", per="sentences") + self.avg(
            "miniwords", per="sentences"
        )

    @formula
    def text_standard(self) -> float:
        """Estimate the US grade level from the consensus of other formulas.

        Returns the most common grade level, from 1 to 18, among: Flesch-Kincaid,
        Flesch reading ease, SMOG, Coleman-Liau, ARI, Dale-Chall, Linsear Write and
        Gunning fog. If there is a tie, the first of these formulas decides.

        This is not a published formula, so it can't be cited.
        """
        reading_ease = self.flesch_reading_ease()
        easier_than = [(90, [5]), (80, [6]), (70, [7]), (60, [8, 9]), (50, [10])]
        easier_than += [(40, [11]), (30, [12])]

        grades: Counter[int] = Counter()

        def add(score: float) -> None:
            grades.update([floor(score), ceil(score), round(score)])

        add(self.flesch_kincaid_grade())
        grades.update(
            next((grade for score, grade in easier_than if reading_ease >= score), [13])
        )
        add(self.__smog())
        add(self.coleman_liau_index())
        add(self.automated_readability_index())
        add(self.dale_chall_readability_score())
        add(self.linsear_write_formula())
        add(self.gunning_fog())

        return float(min(max(grades.most_common(1)[0][0], 1), 18))

    def text_standard_range(self) -> str:
        """Describe `text_standard` as a range of grades.

        Examples:
            >>> text.text_standard_range()
            '7th and 8th grade'
        """
        grade = int(self.text_standard())
        return f"{_ordinal(max(grade - 1, 0))} and {_ordinal(grade)} grade"


def _ordinal(number: int) -> str:
    if number in (11, 12, 13):
        return f"{number}th"
    return f"{number}{({1: 'st', 2: 'nd', 3: 'rd'}).get(number % 10, 'th')}"
