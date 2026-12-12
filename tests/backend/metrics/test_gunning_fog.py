from __future__ import annotations

import pytest

from textstat.backend import metrics
from .. import resources


@pytest.mark.parametrize(
    "text, lang, expected",
    [
        (resources.EMPTY_STR, "en_US", 0.0),
        (resources.EASY_TEXT, "en_US", 6.024),
        (resources.SHORT_TEXT, "en_US", 10.0),
        (resources.PUNCT_TEXT, "en_US", 7.259),
        (resources.LONG_TEXT, "en_US", 12.839),
        (
            resources.EASY_HUNGARIAN_TEXT,
            "hu_HU",
            4.8,
        ),
        (resources.HARD_HUNGARIAN_TEXT, "hu_HU", 9.705),
        (resources.HARD_ACADEMIC_HUNGARIAN_TEXT, "hu_HU", 15.363),
    ],
)
def test_gunning_fog(text: str, lang: str, expected: float) -> None:
    assert round(metrics.gunning_fog(text, lang), 3) == expected


def test_gunning_fog_counts_easy_polysyllabic_words() -> None:
    # Gunning counts every word of three or more syllables as complex,
    # including words that appear on the Dale-Chall easy-word list.
    text = "Everybody saw another beautiful animal."
    # 5 words, 1 sentence, 4 complex words: 0.4 * (5 + 100 * 4 / 5)
    assert round(metrics.gunning_fog(text, "en_US"), 3) == 34.0
