from __future__ import annotations

import re
from typing import ClassVar

from textstat import core
from textstat.core.syllables import SyllableCounter
from textstat.core.wordlist import load_words
from textstat.en import syllables
from textstat.properties import filterableproperty

# The rules for familiar words are from Dale and Chall (1948), "A Formula for Predicting
# Readability: Instructions", pages 38-41. Lorge (1944) has almost the same rules for
# Dale's list of 769 words.

# Endings of familiar plurals, verbs and adverbs, and what they could have replaced
_INFLECTIONS = [
    ("ies", ["y"]),
    ("ied", ["y"]),
    ("s", [""]),
    ("es", [""]),
    ("ed", ["", "e"]),
    ("ing", ["", "e"]),
    ("ly", [""]),
]

# Endings that are only familiar after an adjective: "longer", but not "burner"
_COMPARISONS = [
    ("ier", ["y"]),
    ("iest", ["y"]),
    ("er", ["", "e"]),
    ("est", ["", "e"]),
]

# The words on both lists that can be compared. The papers don't say which they are.
# Lorge also has adverbs, such as "soon".
_ADJECTIVES = frozenset(
    """
    angry big bitter black blue bold brave bright broad brown busy cheap chilly clean
    clear clever close cloudy cold cool cozy cranky crazy creamy cruel curly cute damp
    dandy dark dead dear deep dim dirty dry dull dumb dusty early easy empty faint fair
    fancy fast fat few fine fit flat foggy fond free fresh friendly full funny fuzzy gay
    gentle glad grand grave gray great green happy hard hasty healthy heavy high hilly
    holy homely hot huge humble hungry icy juicy keen kind large late lazy lean light
    likely little lively lonely long loose loud lovely low lucky mad mean merry mighty
    misty muddy narrow nasty naughty near neat new nice noisy odd often old pale pink
    plain pleasant polite poor pretty proud pure purple queer quick quiet rainy raw ready
    red rich ripe rocky rotten rough round rusty sad safe sandy shady sharp shiny short
    shy sick silly simple sleepy slippery slow sly small smart smooth snowy snug soft
    soon sore sorry sour steep sticky stiff still stormy straight strange strong sunny
    sure sweet swift tall tame tan tardy thick thin thirsty tight tiny true ugly unhappy
    unkind warm weak weary wet white wicked wide wild windy wise yellow young
    """.split()
)

# Verbs with a past participle that only adds -n. Those with -en are not familiar.
_N_PARTICIPLES = frozenset(
    """
    arise be blow draw drive forgive give grow know mistake mow rise see sew shake show
    sow take throw
    """.split()
)

# These look like a word with -ly, but add -y
_NOT_ADVERBS = frozenset(["woolly"])

_ABBREVIATIONS = frozenset(
    "u.s a.m p.m am pm jan feb mar apr jun jul aug sep sept oct nov dec".split()
)


class Word(core.Word):
    """An English word.

    Attributes:
        syllable_counter: Looks words up in the CMU Pronouncing Dictionary, and
            estimates the syllables of other words.
    """

    syllable_counter: ClassVar[SyllableCounter | None] = staticmethod(syllables.count)

    @filterableproperty
    def is_difficult(self) -> bool:
        """Whether the word is unfamiliar, according to Dale and Chall.

        A word is familiar if it is on the list of 3,000 words known by most US
        fourth graders, or if it only adds one regular ending to a word on the list:

        - plurals and possessives
        - -s, -ing, -ed and -n (as in "grown") of verbs
        - -er and -est of adjectives
        - -ly

        Hyphenated words are familiar if all of their parts are. Numbers, "U.S.",
        "a.m.", "p.m." and abbreviated months are familiar.

        Dale and Chall also treat names of persons and places as familiar. Names can't
        be recognised reliably, so here they are difficult unless they are on the list.
        """
        return not self.__is_familiar("dale_chall_3000.txt")

    @filterableproperty
    def is_spache_difficult(self) -> bool:
        """Whether the word is unfamiliar, according to Spache.

        Like `is_difficult`, but with the list of 769 easy words from Dale (1931).
        """
        return not self.__is_familiar("dale_769.txt")

    def __is_familiar(self, filename: str) -> bool:
        words = load_words("textstat.en.resources", filename)
        word = re.sub("[’ʼ]", "'", self.text.lower())

        if word.rstrip(".") in _ABBREVIATIONS:
            return True

        return self.__is_inflection(word, words) or all(
            self.__is_inflection(part, words) for part in re.split("[-‐‑_]", word)
        )

    @staticmethod
    def __is_inflection(word: str, words: frozenset[str]) -> bool:
        """Whether a word, or the word that it is a regular inflection of, is listed."""
        word = word.removesuffix("'s")

        if word in words or re.search(r"\d", word):
            return True

        if word.endswith("n") and word[:-1] in words & _N_PARTICIPLES:
            return True

        if word in _NOT_ADVERBS:
            return False

        return any(
            Word.__stems(word, ending, replacements) & familiar
            for endings, familiar in (
                (_INFLECTIONS, words),
                (_COMPARISONS, words & _ADJECTIVES),
            )
            for ending, replacements in endings
            if word.endswith(ending)
        )

    @staticmethod
    def __stems(word: str, ending: str, replacements: list[str]) -> set[str]:
        """The words that an ending could have been added to."""
        stem = word.removesuffix(ending)
        stems = {stem + replacement for replacement in replacements}

        # stopped, running, bigger
        if ending[0] in "ei" and ending != "es" and re.search(r"([^aeiou])\1$", stem):
            stems.add(stem[:-1])
        return stems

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
