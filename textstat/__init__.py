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

# Functions of textstat 0.7 that have another name now
_RENAMED = {
    "smog_index": "Text(...).smog()",
    "dale_chall_readability_score_v2": "Text(...).dale_chall_readability_score()",
    "lexicon_count": "Text(...).word_count",
    "syllable_count": "Text(...).syllables",
    "char_count": "Text(...).character_count",
    "reading_time": "Text(...).reading_time",
    "polysyllabcount": "Text(...).polysyllables",
    "monosyllabcount": "Text(...).monosyllables",
    "long_word_count": "Text(...).long_words",
    "miniword_count": "Text(...).miniwords",
    "difficult_words_list": "Text(...).difficult_words",
    "is_difficult_word": "Word(...).is_difficult",
    "is_easy_word": "Word(...).is_difficult",
    "avg_sentence_length": 'Text(...).avg("words", per="sentences")',
    "words_per_sentence": 'Text(...).avg("words", per="sentences")',
    "avg_syllables_per_word": 'Text(...).avg("syllables", per="words")',
    "avg_character_per_word": 'Text(...).avg("characters", per="words")',
    "avg_letter_per_word": 'Text(...).avg("letters", per="words")',
    "avg_sentence_per_word": 'Text(...).avg("sentences", per="words")',
    "set_lang": "es.Text(...), or another of textstat.languages",
    "set_rounding": "Text(...).flesch_reading_ease(rounding=1)",
    "set_rounding_points": "Text(...).flesch_reading_ease(rounding=1)",
    "fernandez_huerta": "es.Text(...).fernandez_huerta()",
    "szigriszt_pazos": "es.Text(...).szigriszt_pazos()",
    "gutierrez_polini": "es.Text(...).gutierrez_polini()",
    "crawford": "es.Text(...).crawford()",
    "gulpease_index": "it.Text(...).gulpease_index()",
    "wiener_sachtextformel": "de.Text(...).wiener_sachtextformel()",
    "osman": "ar.Text(...).osman()",
}


def __getattr__(name: str):
    # Languages are only loaded when they are used
    if name in languages:
        return importlib.import_module(f"{__name__}.{name}")

    replacement = _RENAMED.get(name)
    if replacement is None and not name.startswith("_") and hasattr(Text, name):
        is_formula = name in Text.formulas()
        replacement = f"Text(...).{name}{'()' if is_formula else ''}"

    hint = f". Use `textstat.{replacement}` in textstat 1.0 and later" * bool(
        replacement
    )
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'{hint}")


def __dir__() -> list[str]:
    return sorted({*globals(), *__all__})
