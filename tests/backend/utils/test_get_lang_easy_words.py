from __future__ import annotations

from functools import partialmethod
from pathlib import Path

import pytest
from textstat.backend import utils
from textstat.backend.utils._get_lang_easy_words import _set_words


@pytest.mark.parametrize(
    "lang, n_words",
    [
        ("en", 2941),
        ("es", 20000),
        ("de", 2941),
        ("fr", 2941),
    ],
)
def test_get_lang_easy_words(lang: str, n_words: int) -> None:
    if lang not in ["en", "es"]:
        with pytest.warns(Warning):
            assert len(utils.get_lang_easy_words(lang)) == n_words
    else:
        assert len(utils.get_lang_easy_words(lang)) == n_words


def test_spanish_words_with_non_utf8_locale(monkeypatch) -> None:
    # Simulate a Windows default encoding without changing the process locale.
    monkeypatch.setattr(Path, "open", partialmethod(Path.open, encoding="cp1252"))

    assert {"también", "años", "día"} <= _set_words("es")
