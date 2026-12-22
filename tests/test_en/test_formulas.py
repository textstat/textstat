"""Behaviour of the English formulas. The scores are in test_verified_texts.py."""

import pytest

from textstat.en import Sentence, Text


def test_reading_time():
    # 6 words, 18 letters, 4 occurrences of repeated words (The, sat), and 2 sentences
    # with word positions 0 + 1 + 2
    expected = 6 * 275 + 18 * 14.69 - 4 * 12.16 - 2 * 3 * 0.23

    assert Text("The cat sat. The dog sat.").reading_time == pytest.approx(expected)


def test_reading_time_of_sentence_equals_text_with_one_sentence():
    text = "This is an example sentence"

    assert Sentence(text).reading_time == Text(text).reading_time


def test_linsear_write_only_uses_the_first_100_words():
    first_100_words = "The cat sat on the mat. " * 16 + "One two three four."

    expected = Text(first_100_words).linsear_write_formula()
    text = Text(first_100_words + " Extraordinarily complicated vocabulary." * 20)

    assert text.linsear_write_formula() == expected


def test_smog_warns_about_short_texts():
    with pytest.warns(UserWarning, match="30 sentences") as warnings:
        Text("A short text.").smog()

    assert warnings[0].filename == __file__


def test_smog_does_not_warn_about_long_texts(recwarn):
    Text("A sentence. " * 30).smog()

    assert not recwarn


@pytest.mark.parametrize(
    "text,grades",
    [
        ("", 0),
        # Lower than grade 1, so limited to 1
        ("I am. He is. We go. " * 5, 1),
        # Far above grade 18, so limited to 18
        ("Incomprehensibility characterizes institutionalization, " * 20, 18),
    ],
)
def test_text_standard_limits(text, grades):
    assert Text(text).text_standard() == grades


def test_text_standard_does_not_warn(recwarn):
    Text("A short text.").text_standard()

    assert not recwarn


def test_text_standard_is_most_common_grade(monkeypatch):
    scores = {
        "flesch_kincaid_grade": 7.2,  # 7, 8, 7
        "flesch_reading_ease": 75,  # 7
        "coleman_liau_index": 7.6,  # 7, 8, 8
        "automated_readability_index": 8.7,  # 8, 9, 9
        "dale_chall_readability_score": 8.1,  # 8, 9, 8
        "linsear_write_formula": 8.4,  # 8, 9, 8
        "gunning_fog": 12.0,
    }
    for name, score in scores.items():
        monkeypatch.setattr(Text, name, lambda self, score=score: score)

    text = Text("A short text.")

    assert text.text_standard() == 8
    assert text.text_standard_range() == "7th and 8th grade"


@pytest.mark.parametrize(
    "grade,expected",
    [
        (1, "0th and 1st grade"),
        (3, "2nd and 3rd grade"),
        (12, "11th and 12th grade"),
        (13, "12th and 13th grade"),
    ],
)
def test_text_standard_range(monkeypatch, grade, expected):
    monkeypatch.setattr(Text, "text_standard", lambda self: float(grade))

    assert Text("A text.").text_standard_range() == expected
