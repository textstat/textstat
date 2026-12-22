from __future__ import annotations

from textstat.es.word import Word


class Span:
    """Spanish-specific properties of sentences and texts."""

    word_class = Word

    @property
    def difficult_words(self) -> list[Word]:
        """Words that aren't common. See `Word.is_difficult`."""
        return self.filter(Word.is_difficult)
