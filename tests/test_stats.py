import pytest

from textstat.core.mixins import Stats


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
