from __future__ import annotations

import pytest

from textstat.backend import metrics
from .. import resources


@pytest.mark.parametrize(
    "text, expected",
    [
        (resources.EMPTY_STR, 0.0),
        (resources.EASY_TEXT, 80.111),
        (resources.SHORT_TEXT, 101.0),
        (resources.PUNCT_TEXT, 74.472),
        (resources.LONG_TEXT, 57.387),
        (resources.ITALIAN_TEXT, 42.333),
    ],
)
def test_gulpease_index(text: str, expected: float) -> None:
    assert round(metrics.gulpease_index(text), 3) == expected


def test_gulpease_index_ignores_punctuation() -> None:
    # Gulpease = 89 + (300 * sentences - 10 * letters) / words, so
    # punctuation must not count towards the letter total.
    text = "Il gatto dorme sul divano, tranquillo."
    # 6 words, 1 sentence, 31 letters
    assert round(metrics.gulpease_index(text), 3) == round(89 + (300 - 310) / 6, 3)
    assert metrics.gulpease_index(text) == metrics.gulpease_index(
        "Il gatto dorme sul divano tranquillo."
    )
