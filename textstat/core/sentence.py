from __future__ import annotations

import re
from typing import ClassVar

from textstat.core.mixins.span import Span
from textstat.core.mixins.stats import Stats
from textstat.core.word import Word
from textstat.properties import filterableproperty

_OPENERS = r"\s\"'“”„‘’«»‹›(\[¿¡"
_CLOSERS = "\"'”’»›)]"


class Sentence(Span, Stats):
    """Represents a single sentence for analysis.

    A Sentence extracts and provides statistics about words within a single
    sentence. It combines functionality from Span and Stats mixins to provide
    comprehensive sentence-level analysis.

    Attributes:
        regex: The regular expression pattern for where a sentence could end.
            `is_boundary` decides whether it does.
        abbreviations: Abbreviations that never end a sentence, such as "dr".
            All abbreviations are lowercase, without the final period.
        final_abbreviations: Abbreviations that end a sentence unless a lowercase
            word follows, such as "etc".
        numeric_abbreviations: Abbreviations that don't end a sentence if a
            number follows, such as "no".
        ordinal_periods: Whether the language writes ordinal numbers with a period,
            such as "3. Mai". If so, a number of one or two digits never ends a
            sentence.
        word_class: The class to use for creating Word objects.
    """

    collection: ClassVar[str] = "sentences"

    regex: ClassVar[re.Pattern] = re.compile(
        rf"([.!?…؟。！？]+)([{re.escape(_CLOSERS)}]*)"
    )
    abbreviations: ClassVar[frozenset[str]] = frozenset()
    final_abbreviations: ClassVar[frozenset[str]] = frozenset()
    numeric_abbreviations: ClassVar[frozenset[str]] = frozenset()
    ordinal_periods: ClassVar[bool] = False

    word_class = Word

    __next_character = re.compile(rf"[{_OPENERS}]*([^{_OPENERS}])")
    __acronym = re.compile(r"[^\W\d_](?:\.[^\W\d_])+")

    @classmethod
    def find_all(cls, text: str) -> list[str]:
        """Find the sentences in a string. Override to use a different splitter.

        Text after the last punctuation mark is a sentence too. Line breaks don't
        end a sentence.
        """
        sentences = []
        start = 0

        for match in cls.regex.finditer(text):
            if cls.is_boundary(text, start, match):
                sentences.append(text[start : match.end()].strip())
                start = match.end()

        if re.search(r"[^\W_]", text[start:]):
            sentences.append(text[start:].strip())

        return sentences

    @classmethod
    def is_boundary(cls, text: str, start: int, match: re.Match) -> bool:
        """Decide whether a punctuation mark ends the sentence.

        Args:
            text: The whole text.
            start: Where the current sentence starts in the text.
            match: The match of `regex` for the punctuation mark.
        """
        sentence = text[start : match.start()]
        mark, closers = match.groups()

        # Numbering, such as "1. First item"
        if not re.search(r"[^\W\d_]", sentence):
            return False

        token = sentence.split()[-1].lstrip("\"'“”„‘’«»‹›([¿¡")
        following = text[match.end() : match.end() + 1]
        next_match = cls.__next_character.match(text, match.end())
        next_character = next_match[1] if next_match else ""

        if not closers and following:
            # 3.5, example.com, "etc., and"
            if following.isdigit() or following.islower() or following in ",;:":
                return False
            # The inside of an acronym
            if mark == "." and following.isalpha() and re.search(r"\b\w$", token):
                return False

        if mark == ".":
            abbreviation = token.lower()
            if abbreviation in cls.abbreviations:
                return False
            if abbreviation in cls.numeric_abbreviations and next_character.isdigit():
                return False
            if abbreviation in cls.final_abbreviations:
                return not next_character.islower()
            if cls.__acronym.fullmatch(token):
                # "U.S. Army", but "at 5 p.m. They left"
                return not (next_character.islower() or token.isupper())
            if cls.ordinal_periods and re.fullmatch(r"\d{1,2}", token):
                return False
            # Initials, such as "J. Smith"
            if len(token) == 1 and token.isupper() and token != "I":
                return False

        # “What?” he asked. Well... maybe.
        if closers or len(mark) > 1 and set(mark) == {"."} or mark == "…":
            return not next_character.islower()

        return True

    @filterableproperty
    def length(self) -> int:
        """The number of words in the sentence.

        Examples:
            >>> sentence = Sentence("This is a test sentence.")
            >>> sentence.length
            5
        """
        return len(self.words)
