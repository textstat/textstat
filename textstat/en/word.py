from __future__ import annotations

import re

from textstat import core
from textstat.core.wordlist import load_words
from textstat.en import syllables
from textstat.properties import filterableproperty

# Endings of regular inflections, and what they could have replaced
_INFLECTIONS = [
    ("ies", ["y"]),
    ("ied", ["y"]),
    ("ier", ["y"]),
    ("iest", ["y"]),
    ("s", [""]),
    ("es", [""]),
    ("ed", ["", "e"]),
    ("ing", ["", "e"]),
    ("er", ["", "e"]),
    ("est", ["", "e"]),
]


class Word(core.Word):
    """An English word.

    Attributes:
        syllable_counter: Looks words up in the CMU Pronouncing Dictionary, and
            estimates the syllables of other words.
    """

    syllable_counter = staticmethod(syllables.count)

    @filterableproperty
    def is_difficult(self) -> bool:
        """Whether the word is unfamiliar, according to Dale and Chall.

        A word is familiar if it is on the list of 3,000 words known by most US
        fourth graders, or if it is a regular inflection of one: plurals,
        possessives, -ed, -ing, -er and -est. Hyphenated words are familiar if all
        of their parts are. Numbers are familiar.

        Dale and Chall also treat names as familiar. Names can't be recognised
        reliably, so here they are difficult unless they are on the list.
        """
        return not self.__is_familiar("dale_chall_3000.txt")

    @filterableproperty
    def is_spache_difficult(self) -> bool:
        """Whether the word is unfamiliar, according to Spache.

        Like `is_difficult`, but with Dale's shorter list of 769 easy words, which most
        children know when they enter first grade.

        The list is from a reprint of Lorge (1944), with its misprints corrected. See
        docs/formulas.md.
        """
        return not self.__is_familiar("dale_769.txt")

    def __is_familiar(self, filename: str) -> bool:
        words = load_words("textstat.en.resources", filename)
        word = re.sub("[’ʼ]", "'", self.text.lower())

        return self.__is_inflection(word, words) or all(
            self.__is_inflection(part, words) for part in re.split("[-‐‑_]", word)
        )

    @staticmethod
    def __is_inflection(word: str, words: frozenset[str]) -> bool:
        """Whether a word, or the word that it is a regular inflection of, is listed."""
        word = word.removesuffix("'s")

        if word in words or re.search(r"\d", word):
            return True

        for ending, replacements in _INFLECTIONS:
            if not word.endswith(ending):
                continue

            stem = word.removesuffix(ending)
            if any(stem + replacement in words for replacement in replacements):
                return True

            # stopped, running, bigger
            doubled = re.search(r"([^aeiou])\1$", stem)
            if ending not in ("s", "es") and doubled and stem[:-1] in words:
                return True

        return False

    @filterableproperty
    def is_complex(self) -> bool:
        """Whether the word is complex, according to Gunning.

        Complex words have three or more syllables. Hyphenated words are only
        complex if one of their parts is. Words that only have three syllables
        because of an -ed or -es ending (e.g. "completed") aren't complex.

        Gunning also excludes names. Names can't be recognised reliably, so they
        aren't excluded here.
        """
        return any(self.__is_complex(part) for part in re.split("[-‐‑_]", self.text))

    def __is_complex(self, part: str) -> bool:
        word = type(self)(part)
        if word.syllables != 3 or not part.lower().endswith(("ed", "es")):
            return word.syllables >= 3

        return not any(type(self)(part[:-end]).syllables == 2 for end in (1, 2))
