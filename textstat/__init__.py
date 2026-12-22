"""Statistics and readability scores of texts.

    >>> import textstat
    >>> text = textstat.Text("The cat sat on the mat. It was happy.")
    >>> text.word_count
    9
    >>> text.flesch_reading_ease(rounding=1)
    108.3

`textstat.Text` is for English. Other languages have the same classes, with their own
formulas: `textstat.es.Text`, `textstat.de.Text`. See `textstat.languages`.
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING

from . import core, en
from .en import Sentence, Text, Word

if TYPE_CHECKING:  # pragma: no cover
    from . import ar, de, es, fr, hu, it, nl, pl, ru

__version__ = "1.0.0rc1"

languages = ("ar", "de", "en", "es", "fr", "hu", "it", "nl", "pl", "ru")

__all__ = [
    "Sentence",
    "Text",
    "Word",
    "ar",
    "core",
    "de",
    "en",
    "es",
    "fr",
    "hu",
    "it",
    "languages",
    "nl",
    "pl",
    "ru",
]


def __getattr__(name: str):
    # Languages are only loaded when they are used
    if name in languages:
        return importlib.import_module(f"{__name__}.{name}")

    # The deprecated functions of textstat 0.7
    if name == "textstat":
        return importlib.import_module(f"{__name__}.textstat")
    if not name.startswith("_"):
        from .textstat import textstat

        if hasattr(textstat, name):
            return getattr(textstat, name)

    message = f"module '{__name__}' has no attribute '{name}'"
    if len(name) == 2:
        message += f". The languages are: {', '.join(languages)}"
    raise AttributeError(message)


def __dir__() -> list[str]:
    return sorted({*globals(), *__all__})
