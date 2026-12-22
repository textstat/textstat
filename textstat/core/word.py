from __future__ import annotations

import re
from typing import ClassVar

from textstat.core.mixins.stats import Stats
from textstat.core.syllables import SyllableCounter
from textstat.properties import filterableproperty

_LETTER = r"[^\W\d_]"

# Python's `\w` doesn't match combining marks, such as decomposed accents and
# Hebrew or Arabic vowel signs.
_MARKS = r"\u0300-\u036f\u0483-\u0487\u0591-\u05c7\u0610-\u061a\u064b-\u065f\u0670"
_CHARACTERS = rf"(?:[^\W_][{_MARKS}]*)+"

_ACRONYM = rf"(?<!\w){_LETTER}(?:\.{_LETTER})+(?!\w)\.?"


class Word(Stats):
    """Represents a single word for analysis.

    A Word provides properties and statistics about individual words,
    including character counts, letter counts, and other word-level metrics.

    Attributes:
        regex: The regular expression pattern used to identify words. It keeps
            acronyms (U.S.A.), numbers (1,000.50), contractions (don't) and
            hyphenated words (well-known) together.
        syllable_counter: A function that returns the number of syllables in a
            string. It receives a lowercase word without hyphens, and with only
            straight apostrophes. Languages must set this.
    """

    collection: ClassVar[str] = "words"

    regex: ClassVar[re.Pattern] = re.compile(
        rf"{_ACRONYM}|\d+(?:[.,]\d+)+\w*|{_CHARACTERS}(?:['’ʼ\-‐‑_]{_CHARACTERS})*"
    )

    syllable_counter: ClassVar[SyllableCounter | None] = None

    __acronym_regex = re.compile(_ACRONYM)

    @classmethod
    def find_all(cls, text: str) -> list[str]:
        """Find the words in a string. Override to change what a word is."""
        return cls.regex.findall(text)

    @filterableproperty
    def length(self) -> int:
        """The number of letters in the word.

        Returns the count of letter characters, which may differ from the
        total number of characters if the word contains punctuation or
        non-letter characters.

        Examples:
            >>> word = Word("hello")
            >>> word.length
            5
        """
        return len(self.letters)

    @filterableproperty
    def syllables(self) -> int:
        """The number of syllables in the word.

        The parts of a hyphenated word are counted separately. Each letter of an
        acronym with periods (U.S.A.) is one syllable.

        Raises:
            NotImplementedError: If the class has no `syllable_counter`.
        """
        # Looked up on the class, so that a plain function doesn't become a method.
        counter = type(self).syllable_counter
        if counter is None:
            raise NotImplementedError(
                "Counting syllables depends on the language. Use the classes of a "
                "language (e.g. `textstat.en`), or set `syllable_counter` on "
                f"your Word class (got {type(self).__module__}.{type(self).__name__})."
            )

        if self.__acronym_regex.fullmatch(self.text):
            return self.length

        word = re.sub("[’ʼ]", "'", self.text.lower())
        return sum(counter(part) for part in re.split("[-‐‑_]", word) if part)
