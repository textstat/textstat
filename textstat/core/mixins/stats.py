from __future__ import annotations

import collections
from collections.abc import Callable
from typing import Any
from unicodedata import category

from textstat.properties import (
    Comparable,
    filterableproperty,
    textproperty,
)


class Stats:
    """Base class providing statistical properties and methods for text analysis.

    This class serves as a foundation for text, sentence, and word analysis,
    providing properties for counting elements (letters, characters, words, etc.)
    and methods for computing averages and statistics.

    For every `textproperty` (e.g. `words`), a class also gets:

    - `unique_words`: the set of distinct words
    - `word_count`: the number of words
    - `word_frequencies`: a Counter of how often each word occurs

    Attributes:
        properties: List of property names that are tracked for statistics.
    """

    properties: list[str]

    letter_count: filterableproperty[int]
    letter_frequencies: filterableproperty[collections.Counter[str]]
    unique_letters: filterableproperty[set[str]]
    character_count: filterableproperty[int]
    character_frequencies: filterableproperty[collections.Counter[str]]
    unique_characters: filterableproperty[set[str]]

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)

        cls.properties = [
            *dict.fromkeys(
                name
                for base in reversed(cls.__mro__)
                for name, value in vars(base).items()
                if isinstance(value, textproperty)
            )
        ]

        for prop in cls.properties:
            singular = prop.removesuffix("s")
            cls.__derive(f"unique_{prop}", prop, set)
            cls.__derive(f"{singular}_count", prop, len)
            cls.__derive(f"{singular}_frequencies", prop, collections.Counter)

    @classmethod
    def __derive(cls, name: str, prop: str, function: Callable) -> None:
        # Don't replace something that a class defines itself.
        if hasattr(cls, name):
            return

        def getter(self):
            return function(getattr(self, prop))

        getter.__name__ = name
        setattr(cls, name, filterableproperty(getter))

    def __new__(cls, *_):
        if cls is Stats:
            raise TypeError(
                "The `Stats` class provides no functionality, so must be subclassed."
            )
        return object.__new__(cls)

    def __init__(self, text: str):
        if not isinstance(text, str):
            raise TypeError(
                f"{type(self).__name__} needs a string, not {type(text).__name__}. "
                "Use Text.load to read a file."
            )
        self.__text = text

    def __getstate__(self) -> dict[str, Any]:
        # Without the stored values of properties, which can't be pickled
        return {k: v for k, v in vars(self).items() if k != "_cache"}

    @filterableproperty
    def text(self) -> str:
        """The original text string.

        Returns:
            The text string that this object was initialized with.
        """
        return self.__text

    @textproperty
    def letters(self) -> list[str]:
        """A list of all letter characters in the text (excluding whitespace).

        Returns:
            List of individual letter characters (Unicode category starting with 'L').
        """
        return [
            *(
                character
                for character in self.characters
                if category(character).startswith("L")
            )
        ]

    @textproperty
    def characters(self) -> list[str]:
        """A list of all characters in the text, excluding whitespace.

        Returns:
            List of individual characters with whitespace removed.
        """
        return [*"".join(self.text.split())]

    def __count(self, attribute: Any) -> int | float:
        """The size of an attribute, given by its name or as a class property."""
        if isinstance(attribute, (textproperty, Comparable)):
            attribute = attribute.prop_name

        if not hasattr(type(self), attribute):
            raise AttributeError(
                f"'{type(self).__name__}' has no attribute '{attribute}' to count. "
                f"Try one of: {', '.join(self.properties)}"
            )

        value = getattr(self, attribute)
        return value if isinstance(value, (int, float)) else len(value)

    def avg(self, attribute: Any, per: Any = None) -> float:
        """Calculate the average of one attribute per another attribute.

        Useful for computing ratios like average words per sentence or
        average syllables per word.

        Args:
            attribute: The attribute to measure, by name (e.g. 'words') or as a
                property of the class (e.g. Text.words).
            per: The attribute to divide by (e.g. 'sentences').
                If None, returns the count of the attribute.

        Returns:
            The average value as a float. Returns 0.0 if division by zero occurs.

        Examples:
            >>> text.avg("words", per="sentences")  # Average words per sentence
            >>> text.avg(Text.syllables, per=Text.words)  # Syllables per word
        """
        total = self.__count(attribute)
        divisor = 1 if per is None else self.__count(per)
        return total / divisor if divisor else 0.0

    def stats(self) -> dict[str, int]:
        """Get a dictionary of basic statistics for all tracked properties.

        Returns:
            Dictionary mapping property names to their counts (lengths).

        Examples:
            >>> text.stats()
            {'letters': 189, 'characters': 196, 'words': 42, 'sentences': 3}
        """
        return {prop: len(getattr(self, prop)) for prop in self.properties}

    def stats_full(self) -> dict[str, int]:
        """Get the statistics from `stats`, with the unique count of each property.

        Examples:
            >>> text.stats_full()
            {'words': 42, ..., 'unique_words': 35, ...}
        """
        return {
            **self.stats(),
            **{
                f"unique_{prop}": len(getattr(self, f"unique_{prop}"))
                for prop in self.properties
            },
        }

    def __eq__(self, other: object) -> bool:
        if isinstance(other, (str, self.__class__)):
            return self.text == other
        return super().__eq__(other)

    def __hash__(self) -> int:
        return hash(self.text)

    def __str__(self) -> str:
        return self.__text

    def __repr__(self) -> str:
        shown_text = self.text[:20] + "..." if len(self.text) > 20 else self.text
        return f"{self.__class__.__name__}('{shown_text}')"
