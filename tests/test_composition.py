"""The parts of a language can be swapped by subclassing."""

import re

import pytest

from textstat import core, en
from textstat.citation import citeable
from textstat.core.mixins import Lix
from textstat.core.syllables import count_nuclei
from textstat.en import mixins
from textstat.formula import formula


class ThreeSyllables(en.Word):
    syllable_counter = lambda word: 3


class Text(en.Text):
    word_class = ThreeSyllables


def test_swapped_word_class_is_used_everywhere():
    text = Text("One two. Three.")

    assert text.syllables == 9
    assert len(text.polysyllables) == 3
    assert text.flesch_reading_ease() == 206.835 - 1.015 * 1.5 - 84.6 * 3
    assert all(isinstance(word, ThreeSyllables) for word in text)
    assert all(isinstance(w, ThreeSyllables) for s in text.sentences for w in s)
    assert isinstance(text.sentences[0], en.Sentence)


def test_swapping_does_not_change_the_original():
    assert en.Text("One two. Three.").syllables == 3
    assert en.Sentence.word_class is en.Word
    assert en.Text.sentence_class is en.Sentence


def test_filter_with_the_properties_of_either_class():
    text = Text("One two. Three.")

    assert text.filter(ThreeSyllables.length > 3) == ["Three"]
    assert text.filter(en.Word.length > 3) == ["Three"]
    assert text.filter(Text.sentence_class.length > 1) == ["One two."]


def test_swapped_abbreviations():
    class Sentence(en.Sentence):
        abbreviations = en.Sentence.abbreviations | {"foo"}

    class Text(en.Text):
        sentence_class = Sentence

    assert en.Text("A foo. Bar and Dr. Smith.").sentence_count == 2
    assert Text("A foo. Bar and Dr. Smith.").sentence_count == 1


def test_swapped_tokenisers():
    class Word(core.Word):
        regex = re.compile("[a-z]+")

    class Lines(core.Sentence):
        @classmethod
        def find_all(cls, text):
            return text.splitlines()

    class Text(core.Text):
        word_class = Word
        sentence_class = Lines

    text = Text("one. two-three\nfour")

    assert text.words == ["one", "two", "three", "four"]
    assert text.sentences == ["one. two-three", "four"]
    assert text.sentences[0].words == ["one", "two", "three"]


def test_new_language():
    class Word(core.Word):
        syllable_counter = count_nuclei("[aeiou]")

    class Text(Lix, core.Text):
        word_class = Word

        @citeable(authors=["Me"], title="A formula", year=2026)
        @formula
        def syllables_per_sentence(self):
            return self.avg("syllables", per="sentences")

    text = Text("Banana. Kiwi.")

    assert Text.formulas() == ["lix", "rix", "syllables_per_sentence"]
    assert text.syllables_per_sentence() == 2.5
    assert text.syllables_per_sentence(rounding=0) == 2
    assert Text("").syllables_per_sentence() == 0.0
    assert "A formula" in Text.syllables_per_sentence.cite()


def test_mixin_order_does_not_matter():
    class One(mixins.Span, core.Text):
        word_class = en.Word

    class Two(core.Text, mixins.Span):
        word_class = en.Word

    text = "The enchantress. Hello."

    assert One(text).syllables == Two(text).syllables == 6
    assert One(text).difficult_words == Two(text).difficult_words == ["enchantress"]
    assert One(text).reading_time == Two(text).reading_time


def test_core_has_no_syllable_counter():
    with pytest.raises(NotImplementedError, match="textstat.en"):
        _ = core.Text("Hello").syllables


def test_custom_property_is_not_replaced():
    class Text(core.Text):
        @property
        def word_count(self):  # ty: ignore[incompatible-property-override]
            return "mine"

    assert Text("one two").word_count == "mine"
