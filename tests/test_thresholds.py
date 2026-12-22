"""Words and scores that are exactly on, and just past, the limits of the formulas."""

import pytest

import textstat
from textstat.en.syllables import estimate


def test_lengths():
    text = textstat.Text("one four letter letters")

    assert text.miniwords == ["one"]
    assert text.long_words == ["letters"]


def test_syllables():
    text = textstat.Text("cat table banana")

    assert text.monosyllables == ["cat"]
    assert text.polysyllables == ["banana"]


@pytest.mark.parametrize(
    "easy_words,expected",
    [
        # 5% difficult words, so no adjustment
        (19, 0.1579 * 5 + 0.0496 * 20),
        (18, 0.1579 * 100 / 19 + 0.0496 * 19 + 3.6365),
    ],
)
def test_dale_chall_adjustment(easy_words, expected):
    text = textstat.Text("cat " * easy_words + "heliotrope.")

    assert text.dale_chall_readability_score() == pytest.approx(expected)


@pytest.mark.parametrize("points,expected", [(20, 9), (21, 10.5)])
def test_linsear_write_above_20(points, expected):
    assert textstat.Text("cat " * points).linsear_write_formula() == expected


@pytest.mark.parametrize(
    "language,word,syllables,is_complex",
    [
        ("pl", "kobieta", 3, False),
        ("pl", "ekonomia", 4, True),
        ("hu", "telefonál", 4, False),
        ("hu", "matematika", 5, True),
    ],
)
def test_complex_words_of_gunning_fog(language, word, syllables, is_complex):
    text = getattr(textstat, language).Text(word)

    assert text.syllables == syllables
    assert text.gunning_fog() == pytest.approx(0.4 * (1 + 100 * is_complex))


@pytest.mark.parametrize(
    "word,hard",
    [
        ("\u0643\u062a\u0628\u062a", 4),  # 4 syllables
        ("\u0643\u062a\u0628\u062a\u0645", 5 + 1),  # 5 syllables, so complex
        ("\u0645\u0643\u062a\u0628\u062a\u064a", 6 + 1 + 1),  # 6 letters, so long
    ],
)
def test_osman(word, hard):
    expected = 200.791 - 1.015 - 24.181 * hard

    assert textstat.ar.Text(word).osman() == pytest.approx(expected)


@pytest.mark.parametrize("word,syllables", [("fable", 2), ("sophism", 3)])
def test_estimated_endings(word, syllables):
    assert estimate(word) == syllables
