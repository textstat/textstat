import pickle

import pytest

import textstat
from textstat import core
from textstat.core.mixins import Stats
from textstat.properties import filterableproperty, textproperty


class Text(Stats): ...


def test_stats_cant_be_instantiated():
    with pytest.raises(TypeError):
        Stats("")


def test_stats_can_be_equal_to_string():
    assert Text("this is a test") == "this is a test"


def test_stats_can_be_equal_to_each_other():
    assert Text("this is a test") == Text("this is a test")


def test_stats_output():
    text = Text("this is a test?")

    assert text.stats() == {"characters": 12, "letters": 11}


def test_full_stats_output():
    text = Text("this is a test?")

    assert text.stats_full() == {
        "characters": 12,
        "letters": 11,
        "unique_characters": 7,
        "unique_letters": 6,
    }

    text = Text("aaaaaaaaaa")

    assert text.stats_full() == {
        "characters": 10,
        "letters": 10,
        "unique_characters": 1,
        "unique_letters": 1,
    }


def test_derived_properties():
    text = Text("aab")

    assert text.letter_count == 3
    assert text.letter_frequencies == {"a": 2, "b": 1}
    assert text.unique_letters == {"a", "b"}


def test_avg_with_names_and_properties():
    text = Text("ab?")

    assert text.avg("letters", per="characters") == 2 / 3
    assert text.avg(Text.letters, per=Text.characters) == 2 / 3
    assert text.avg("letters") == 2
    assert Text("").avg("letters", per="characters") == 0


def test_avg_of_unknown_attribute():
    with pytest.raises(AttributeError, match="'wrods'.*letters"):
        Text("ab").avg("wrods")


def test_properties_are_calculated_once():
    calls = []

    class Word(core.Word):
        @filterableproperty
        def is_counted(self):
            calls.append(self.text)
            return True

    class Text(core.Text):
        word_class = Word

    text = Text("one two")

    assert text.filter(Word.is_counted) == text.filter(Word.is_counted)
    assert calls == ["one", "two"]


def test_changing_a_result_does_not_change_the_text():
    text = core.Text("one two")

    text.words.clear()
    text.unique_words.clear()
    text.word_frequencies.clear()

    assert text.words == ["one", "two"]
    assert text.unique_words == {"one", "two"}
    assert text.word_frequencies == {"one": 1, "two": 1}


def test_property_can_use_the_one_it_replaces():
    class Text(core.Text):
        @textproperty
        def words(self):
            return super().words[1:]

    text = Text("one two three")

    assert text.words == text.words == ["two", "three"]
    assert text.word_count == 2


def test_pickle_after_use():
    text = textstat.Text("One two. Three.")
    _ = text.flesch_reading_ease()

    copy = pickle.loads(pickle.dumps(text))

    assert copy == text
    assert copy.words == text.words


def test_equal_words_share_an_object():
    first, other, last = core.Text("one One one").words

    assert first is last
    assert first is not other
