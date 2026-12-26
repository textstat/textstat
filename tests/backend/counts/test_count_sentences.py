from __future__ import annotations

import pytest
from textstat import textstat
from textstat.backend import counts
from .. import resources


@pytest.mark.parametrize(
    "text,expected",
    [
        (resources.EMPTY_STR, 0),
        (resources.EASY_TEXT, 11),
        (resources.SHORT_TEXT, 1),
        (resources.PUNCT_TEXT, 5),
        (resources.LONG_TEXT, 17),
        (resources.LONG_RUSSIAN_TEXT_GUILLEMETS, 16),
        (resources.HARD_HUNGARIAN_TEXT, 3),
        (resources.HARD_ACADEMIC_HUNGARIAN_TEXT, 6),
    ],
)
def test_count_sentences(text: str, expected: int) -> None:
    assert counts.count_sentences(text) == expected


@pytest.mark.parametrize("terminator", ["．", "！", "？"])
def test_count_sentences_fullwidth_terminator(terminator: str) -> None:
    text = f"The model is ready{terminator} Please run the checks."
    assert counts.count_sentences(text) == 2


def test_readability_counts_arabic_question_mark() -> None:
    text = "هل وصلت الرسالة؟ نعم وصلت الرسالة!"
    assert textstat.sentence_count(text) == 2
    assert textstat.words_per_sentence(text) == 3.0
