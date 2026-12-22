"""Count the syllables of English words."""

from __future__ import annotations

import re
from functools import lru_cache
from importlib import resources

_VOWELS = re.compile(r"[aeiouy]+")

# Endings with an "e" that is written, but not pronounced
_SILENT_E = re.compile(
    r"""
    (?<=[^aeiouy])(?:
        e                          # make
        | (?<![sxzcg])(?<!sh)(?<!ch)es  # makes, but not "places"
        | (?<![td])ed              # baked, but not "wanted"
        | e(?=ly$|ness$|less$|ful$|ment$|some$)  # lonely, movement
    )
    (?=$|ly$|ness$|less$|ful$|ment$|some$)
    """,
    re.VERBOSE,
)

# Written with one group of vowels, but pronounced as two syllables
_HIATUS = re.compile(
    r"""
    (?<![tcsgx])i[ao](?!u|te)      # dial, violin, but not "nation"
    | [^qg]u[ao](?!r)              # usual, duo
    | eo(?!u|n$|ns$)               # video, but not "pigeon"
    | iu                           # radium
    | (?<=[aeiouy])ing             # being, trying
    | (?<=[aeo]y)ers?$             # player
    | i(?:ers?|est)$               # easier
    | iate                         # appreciate
    | ism$|sms$                    # realism
    | n't$                         # didn't
    | (?<=[^aeiouy])les?$          # table
    """,
    re.VERBOSE,
)


@lru_cache(maxsize=1)
def _dictionary() -> dict[str, int]:
    """Syllables by word. Line n of the file has the words with n syllables."""
    file = resources.files("textstat.en.resources").joinpath("syllables.txt")
    return {
        word: count
        for count, line in enumerate(
            file.read_text(encoding="utf-8").splitlines(), start=1
        )
        for word in line.split()
    }


def estimate(word: str) -> int:
    """Estimate the number of syllables in a word from its spelling."""
    word = re.sub("ically$", "icly", word)  # basically
    without_silent_e = _SILENT_E.sub("", word)
    return max(1, len(_VOWELS.findall(without_silent_e)) + len(_HIATUS.findall(word)))


def _from_parts(word: str) -> int | None:
    """Count a word that is made of words in the dictionary, such as "houseboat"."""
    dictionary = _dictionary()

    if word.endswith("'s") and (base := dictionary.get(word[:-2])):
        return base + bool(re.search("(?:[sxz]|[cs]h|[cg]e)'s$", word))

    # The longest first part is the most likely one.
    for split in range(len(word) - 4, 3, -1):
        if word[:split] in dictionary and word[split:] in dictionary:
            return dictionary[word[:split]] + dictionary[word[split:]]

    return None


def count(word: str) -> int:
    """Count the syllables in a lowercase word.

    Uses the CMU Pronouncing Dictionary. If a word has more than one
    pronunciation, the first one counts. Words that aren't in the dictionary are
    split into two words that are, or else estimated from their spelling.
    """
    return _dictionary().get(word) or _from_parts(word) or estimate(word)
