from __future__ import annotations

from typing import TYPE_CHECKING

from textstat.citation import JournalSource, citeable
from textstat.en.word import Word
from textstat.properties import typedproperty

if TYPE_CHECKING:  # pragma: no cover
    from textstat.core.mixins import Span as _Base
    from textstat.properties import textproperty
else:
    _Base = object


class Span(_Base):
    """English-specific properties of sentences and texts."""

    word_class = Word

    # From `Stats`
    letters: textproperty[list[str]]

    if TYPE_CHECKING:  # pragma: no cover
        # The words of `word_class`, for type checkers
        @textproperty
        def words(self) -> list[Word]: ...  # ty: ignore[incompatible-attribute-override]

    @property
    def difficult_words(self) -> list[Word]:
        """Words that are unfamiliar, according to Dale and Chall.

        See `Word.is_difficult`.
        """
        return self.filter(Word.is_difficult)

    @property
    def complex_words(self) -> list[Word]:
        """Words that are complex, according to Gunning.

        See `Word.is_complex`.
        """
        return self.filter(Word.is_complex)

    @citeable(
        authors=["Demberg, Vera", "Keller, Frank"],
        title="Data from eye-tracking corpora as evidence for theories of syntactic processing complexity",
        year=2008,
        source=JournalSource(name="Cognition", volume=109, issue=2, pages="193-210"),
        doi="10.1016/j.cognition.2008.07.008",
    )
    @typedproperty
    def reading_time(self) -> float:
        """Estimate the reading time in milliseconds.

        Uses a regression model based on eye-tracking data to estimate
        how long it would take to read this text. The model accounts for:
        - Base time per word (275ms)
        - Character length effects (14.69ms per character)
        - Word frequency effects (-12.16ms for repeated words)
        - Sentence position effects (-0.23ms per position)

        Reference:
            Demberg, Vera, and Frank Keller.
            "Data from eye-tracking corpora as evidence for theories of
            syntactic processing complexity."
            Cognition 109.2 (2008): 193-210.

        Returns:
            Estimated reading time in milliseconds.

        Examples:
            >>> text = Text("This is a sample sentence.")
            >>> text.reading_time  # Returns time in milliseconds
            1523.45
        """
        word_base_ms = 275  # INTERCEPT
        character_ms = 14.69  # WORDLENGTH
        frequent_word_ms = -12.16  # WORDFREQUENCY
        sentence_position_ms = -0.23  # SENTENCEPOSITION

        # A sentence only has itself
        total: float = sum(
            sentence_position_ms * sum(range(sentence.length))
            for sentence in getattr(self, "sentences", [self])
        )

        total += len(self.words) * word_base_ms
        total += len(self.letters) * character_ms
        total += sum(
            frequent_word_ms * frequency
            for frequency in self.word_frequencies.values()
            if frequency > 1
        )

        return total
