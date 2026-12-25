from __future__ import annotations

import pytest

from textstat import textstat


@pytest.mark.parametrize(
    "word, difficult, easy",
    [
        ("family.", False, True),
        ("family ", False, True),
        ("(FAMILY)", False, True),
        ("fragile!", True, False),
        ("!!!", False, False),
        ("family life", False, False),
    ],
)
def test_classify_word_at_zero_syllable_threshold(
    word: str, difficult: bool, easy: bool
) -> None:
    assert textstat.is_difficult_word(word, syllable_threshold=0) is difficult
    assert textstat.is_easy_word(word, syllable_threshold=0) is easy


def test_punctuated_word_uses_same_vocabulary_as_text() -> None:
    assert not textstat.difficult_words_list("family.")
    assert not textstat.is_difficult_word("family.")
