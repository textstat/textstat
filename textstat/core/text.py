from __future__ import annotations

from collections import Counter
from os import PathLike
from typing import Protocol

from textstat.core import mixins
from textstat.core.sentence import Sentence
from textstat.core.word import Word
from textstat.properties import textproperty


class _Readable(Protocol):  # pragma: no cover
    def read(self) -> str: ...


class Text(mixins.Stats, mixins.Span):
    """Represents a text document for analysis.

    The Text class provides methods for analyzing text at the document level,
    including extracting sentences and words, and computing various statistics.
    It combines functionality from Stats and Span mixins.

    Attributes:
        sentence_class: The class to use for creating Sentence objects.
        word_class: The class to use for creating Word objects. The sentences of
            the text use it too, so a subclass only has to set it here.
    """

    sentence_class = Sentence
    word_class = Word

    sentence_count: int
    sentence_frequencies: Counter[Sentence]
    unique_sentences: set[Sentence]

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)

        if cls.sentence_class.word_class is not cls.word_class:
            cls.sentence_class = type(
                cls.sentence_class.__name__,
                (cls.sentence_class,),
                {
                    "__module__": cls.__module__,
                    "__doc__": cls.sentence_class.__doc__,
                    "word_class": cls.word_class,
                },
            )

    @classmethod
    def formulas(cls) -> list[str]:
        """The names of the readability formulas of this class.

        Examples:
            >>> Text.formulas()
            ['automated_readability_index', 'coleman_liau_index', ...]
        """
        return [
            name
            for name in dir(cls)
            if getattr(getattr(cls, name, None), "is_formula", False)
        ]

    def scores(self, rounding: int | None = None) -> dict[str, float]:
        """Calculate all readability formulas of this class.

        Args:
            rounding: The number of decimal places to round the scores to.

        Examples:
            >>> text.scores(rounding=1)
            {'automated_readability_index': 5.3, 'coleman_liau_index': 6.0, ...}
        """
        return {
            name: getattr(self, name)(rounding=rounding) for name in self.formulas()
        }

    @classmethod
    def load(cls, file_or_path: _Readable | str | PathLike) -> Text:
        """Load text from a file or file-like object.

        Args:
            file_or_path: Either a file path or a file-like object
                with a read() method. Files are opened with UTF-8 encoding
                (with BOM support via utf-8-sig).

        Returns:
            A Text instance containing the loaded text.

        Examples:
            >>> text = Text.load("document.txt")

            or:

            >>> with open("file.txt") as f:
            ...     text = Text.load(f)
        """
        if hasattr(file_or_path, "read"):
            text: str = file_or_path.read()
        else:
            with open(file_or_path, "r", encoding="utf-8-sig") as f:
                text: str = f.read()

        return cls(text)

    @textproperty
    def sentences(self) -> list[Sentence]:
        """A list of all sentences found in the text, as `sentence_class` objects."""
        return [
            self.sentence_class(sentence)
            for sentence in self.sentence_class.find_all(self.text)
        ]
