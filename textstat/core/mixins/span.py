from __future__ import annotations

from collections import Counter

from textstat.core.word import Word
from textstat.properties import (
    Condition,
    Item,
    filterableproperty,
    textproperty,
)


class Span:
    """A span can be a paragraph, a sentence, or a whole text.

    This mixin provides functionality for text spans that contain words,
    including the ability to extract words and filter them based on properties.
    """

    word_class: type[Word] = Word

    # From `Stats`
    text: filterableproperty[str]
    word_count: filterableproperty[int]
    word_frequencies: filterableproperty[Counter[Word]]
    unique_words: filterableproperty[set[Word]]

    @textproperty
    def words(self) -> list[Word]:
        """A list of all words found in this span, as `word_class` objects."""
        found = self.word_class.find_all(self.text)
        # Texts repeat most words, so equal words share an object to save memory
        distinct = {word: self.word_class(word) for word in {*found}}
        return [distinct[word] for word in found]

    @filterableproperty
    def syllables(self) -> int:
        """The total number of syllables in all words.

        Raises:
            NotImplementedError: If `word_class` has no syllable counter.
        """
        return sum(word.syllables for word in self.words)

    @property
    def long_words(self) -> list[Word]:
        """Words with more than six letters."""
        return self.filter(Word.length > 6)

    @property
    def miniwords(self) -> list[Word]:
        """Words with three letters or fewer."""
        return self.filter(Word.length <= 3)

    @property
    def monosyllables(self) -> list[Word]:
        """Words with one syllable."""
        return self.filter(Word.syllables == 1)

    @property
    def polysyllables(self) -> list[Word]:
        """Words with three or more syllables."""
        return self.filter(Word.syllables >= 3)

    def filter(self, condition: Condition[Item]) -> list[Item]:
        """Find the words or sentences for which a condition is true.

        This method allows filtering using property comparisons, such as
        finding all words with 3 or more syllables or all sentences with
        specific lengths.

        Args:
            condition: A comparison made from a class property (e.g.
                Word.syllables >= 3), or the property itself to find the items
                for which it is true (e.g. Word.is_difficult). Combine conditions
                with `&` (and), `|` (or) and `~` (not).

        Returns:
            List of Word or Sentence objects that match the condition.

        Examples:
            >>> text.filter(Word.syllables >= 3)  # Words with 3+ syllables
            >>> text.filter(Word.length > 6)  # Words longer than 6 letters
            >>> text.filter(Sentence.length < 5)  # Short sentences
            >>> text.filter((Word.length > 6) & ~Word.is_difficult)
        """
        if not isinstance(condition, Condition):
            raise TypeError(
                f"filter needs a condition, such as Word.length > 6, not {condition!r}"
            )

        if not hasattr(self, condition.collection):
            raise TypeError(f"A {type(self).__name__} has no {condition.collection}")

        items = getattr(self, condition.collection)
        return [item for item in items if condition.compare(item)]

    def __iter__(self):
        return iter(self.words)
