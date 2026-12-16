from __future__ import annotations

import pytest
from textstat.backend import counts


@pytest.mark.parametrize(
    "text,expected",
    [
        # kataba: three short syllables
        ("\u0643\u064e\u062a\u064e\u0628\u064e", 3),
        # kitabun: one short, one long and one tanween (long and stress count double)
        ("\u0643\u0650\u062a\u064e\u0627\u0628\u064c", 5),
    ],
)
def test_count_arabic_syllables(text: str, expected: int) -> None:
    assert counts.count_arabic_syllables(text) == expected
