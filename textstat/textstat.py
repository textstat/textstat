"""The functions of textstat 0.7, for code that hasn't moved to 1.0 yet.

They take the same arguments, and return the same type of result, but they count and
calculate like 1.0 does. Each one warns with what to use instead. They will be removed in
version 2.0.

See docs/migration.md.
"""

from __future__ import annotations

import functools
import importlib
import re
import warnings
from collections.abc import Callable
from types import FunctionType
from typing import Any, cast

from textstat import en, languages
from textstat.core import Word


def _deprecated(replacement: str) -> Callable[[Callable], Callable]:
    """Warn when a method is called, with an example of what to use instead.

    `{text}` in the replacement is a text in the current language.
    """

    def decorator(method: Callable) -> Callable:
        name = cast(FunctionType, method).__name__

        @functools.wraps(method)
        def wrapper(self, *args, **kwargs):
            language = "" if self._lang == "en" else f"{self._lang}."
            instead = replacement.format(text=f"textstat.{language}Text(text)")
            warnings.warn(
                f"textstat.{name}() is deprecated, and will be removed in "
                f"version 2.0. Use {instead} instead.",
                DeprecationWarning,
                stacklevel=2,
            )
            return method(self, *args, **kwargs)

        return wrapper

    return decorator


@functools.cache
def _text_class(lang: str) -> type[en.Text]:
    """The Text class of a language, with the English formulas that it doesn't have.

    In 0.7, languages used the English version of a formula if they had no other.
    """
    if lang == "en":
        return en.Text

    language = importlib.import_module(f"textstat.{lang}")
    word_class = type("Word", (language.Word, en.Word), {})
    sentence_class = type(
        "Sentence", (language.Sentence, en.Sentence), {"word_class": word_class}
    )
    return type(
        "Text",
        (language.Text, en.Text),
        {"word_class": word_class, "sentence_class": sentence_class},
    )


class textstatistics:
    """The class behind the functions of textstat 0.7."""

    def __init__(self) -> None:
        self._lang = "en"
        self._points: int | None = None
        self._rm_apostrophe = True

    def _text(self, text: str, lang: str | None = None) -> Any:
        return _text_class(lang or self._lang)(text)

    def _round(self, number: float) -> float:
        return number if self._points is None else round(number, self._points)

    def _score(self, text: str, name: str, *args, lang: str | None = None) -> float:
        lang = lang or self._lang
        native = importlib.import_module(f"textstat.{lang}").Text
        if name not in native.formulas():
            warnings.warn(
                f"There is no {name} for '{lang}'. This score uses the formula for "
                "English, so it may not mean much. Choose from: "
                f"{', '.join(native.formulas())}.",
                stacklevel=4,
            )
        return self._round(getattr(self._text(text, lang), name)(*args))

    # Settings

    @_deprecated("the Text class of a language, such as textstat.es.Text(text),")
    def set_lang(self, lang: str) -> None:
        root = re.split("[-_]", lang.lower())[0]
        if root not in languages:
            raise ValueError(
                f"Unsupported language '{lang}'. Choose from: {', '.join(languages)}"
            )
        self._lang = root

    @_deprecated("the `rounding` argument, such as {text}.lix(rounding=1),")
    def set_rounding_points(self, points: int | None) -> None:
        self._points = points

    @_deprecated("the `rounding` argument, such as {text}.lix(rounding=1),")
    def set_rounding(self, rounding: bool, points: int | None = None) -> None:
        self._points = points if rounding else None

    @_deprecated("{text}.words")
    def set_rm_apostrophe(self, rm_apostrophe: bool) -> None:
        self._rm_apostrophe = rm_apostrophe

    # Counts

    @_deprecated("{text}.character_count")
    def char_count(self, text: str, ignore_spaces: bool = True) -> int:
        return self._text(text).character_count if ignore_spaces else len(text)

    @_deprecated("{text}.letter_count")
    def letter_count(self, text: str, ignore_spaces: bool | None = None) -> int:
        return self._text(text).letter_count

    @_deprecated("{text}.words")
    def remove_punctuation(self, text: str) -> str:
        if self._rm_apostrophe:
            return re.sub(r"[^\w\s]", "", text)
        text = re.sub(r"\'(?![tsd]|ve|ll|re)", "", text)
        return re.sub(r"[^\w\s\']", "", text)

    @_deprecated("{text}.word_count")
    def lexicon_count(
        self,
        text: str,
        removepunct: bool = True,
        split_contractions: bool = False,
        split_hyphens: bool = False,
    ) -> int:
        if split_hyphens:
            text = text.replace("-", " ")
        if split_contractions:
            text = re.sub(r"['’](?=(?:[tsd]|ve|ll|re)\b)", " ", text)
        return self._text(text).word_count if removepunct else len(text.split())

    @_deprecated("len({text}.miniwords)")
    def miniword_count(self, text: str, max_size: int = 3) -> int:
        return len(self._text(text).filter(Word.length <= max_size))

    @_deprecated("len({text}.long_words)")
    def long_word_count(self, text: str, threshold: int = 6) -> int:
        return len(self._text(text).filter(Word.length > threshold))

    @_deprecated("{text}.syllables")
    def syllable_count(self, text: str, lang: str | None = None) -> int:
        return self._text(text).syllables

    @_deprecated("{text}.sentence_count")
    def sentence_count(self, text: str) -> int:
        return self._text(text).sentence_count

    @_deprecated("len({text}.polysyllables)")
    def polysyllabcount(self, text: str) -> int:
        return len(self._text(text).polysyllables)

    @_deprecated("len({text}.monosyllables)")
    def monosyllabcount(self, text: str) -> int:
        return len(self._text(text).monosyllables)

    # Averages

    def _avg(self, text: str, attribute: str, per: str) -> float:
        return self._round(self._text(text).avg(attribute, per=per))

    @_deprecated('{text}.avg("words", per="sentences")')
    def avg_sentence_length(self, text: str) -> float:
        return self._avg(text, "words", "sentences")

    @_deprecated('{text}.avg("words", per="sentences")')
    def words_per_sentence(self, text: str) -> float:
        return self._avg(text, "words", "sentences")

    @_deprecated('{text}.avg("syllables", per="words")')
    def avg_syllables_per_word(self, text: str, interval: int | None = None) -> float:
        average = self._text(text).avg("syllables", per="words")
        return self._round(average * (interval or 1))

    @_deprecated('{text}.avg("characters", per="words")')
    def avg_character_per_word(self, text: str) -> float:
        return self._avg(text, "characters", "words")

    @_deprecated('{text}.avg("letters", per="words")')
    def avg_letter_per_word(self, text: str) -> float:
        return self._avg(text, "letters", "words")

    @_deprecated('{text}.avg("sentences", per="words")')
    def avg_sentence_per_word(self, text: str) -> float:
        return self._avg(text, "sentences", "words")

    # Difficult words

    def _difficult_words(
        self, text: str, threshold: int, unique: bool, stacklevel: int = 4
    ) -> list[str]:
        if self._lang != "en":
            warnings.warn(
                f"There is no list of easy words for '{self._lang}'. This uses the list "
                "for English, so most words are difficult.",
                stacklevel=stacklevel,
            )
        words = [
            word.text
            for word in self._text(text).difficult_words
            if word.syllables >= threshold
        ]
        return [*dict.fromkeys(words)] if unique else words

    @_deprecated("len(textstat.Text(text).difficult_words)")
    def difficult_words(
        self, text: str, syllable_threshold: int = 2, unique: bool = True
    ) -> int:
        return len(self._difficult_words(text, syllable_threshold, unique))

    @_deprecated("textstat.Text(text).difficult_words")
    def difficult_words_list(
        self, text: str, syllable_threshold: int = 2, unique: bool = True
    ) -> list[str]:
        return self._difficult_words(text, syllable_threshold, unique)

    def _is_difficult_word(self, word: str, threshold: int) -> bool:
        return len(word.split()) == 1 and bool(
            self._difficult_words(word, threshold, True, stacklevel=5)
        )

    @_deprecated("textstat.Word(word).is_difficult")
    def is_difficult_word(self, word: str, syllable_threshold: int = 2) -> bool:
        return self._is_difficult_word(word, syllable_threshold)

    @_deprecated("not textstat.Word(word).is_difficult")
    def is_easy_word(self, word: str, syllable_threshold: int = 2) -> bool:
        return len(word.split()) == 1 and not self._is_difficult_word(
            word, syllable_threshold
        )

    # Formulas

    @_deprecated("{text}.flesch_reading_ease()")
    def flesch_reading_ease(self, text: str) -> float:
        return self._score(text, "flesch_reading_ease")

    @_deprecated("{text}.flesch_kincaid_grade()")
    def flesch_kincaid_grade(self, text: str) -> float:
        return self._score(text, "flesch_kincaid_grade")

    @_deprecated("{text}.smog()")
    def smog_index(self, text: str) -> float:
        return self._score(text, "smog")

    @_deprecated("{text}.coleman_liau_index()")
    def coleman_liau_index(self, text: str) -> float:
        return self._score(text, "coleman_liau_index")

    @_deprecated("{text}.automated_readability_index()")
    def automated_readability_index(self, text: str) -> float:
        return self._score(text, "automated_readability_index")

    @_deprecated("{text}.linsear_write_formula()")
    def linsear_write_formula(
        self, text: str, strict_lower: bool = False, strict_upper: bool = True
    ) -> float:
        parsed = self._text(text)
        if strict_lower and parsed.word_count < 100:
            return 0.0
        if strict_upper or not parsed.words:
            return self._score(text, "linsear_write_formula")

        # The whole text, instead of its first 100 words
        points = parsed.word_count + 2 * len(parsed.polysyllables)
        score = points / parsed.sentence_count
        return self._round(score / 2 if score > 20 else (score - 2) / 2)

    @_deprecated("{text}.dale_chall_readability_score()")
    def dale_chall_readability_score(self, text: str) -> float:
        return self._score(text, "dale_chall_readability_score")

    @_deprecated("{text}.dale_chall_readability_score()")
    def dale_chall_readability_score_v2(self, text: str) -> float:
        return self._score(text, "dale_chall_readability_score")

    @_deprecated("{text}.gunning_fog()")
    def gunning_fog(self, text: str) -> float:
        return self._score(text, "gunning_fog")

    @_deprecated("{text}.lix()")
    def lix(self, text: str) -> float:
        return self._score(text, "lix")

    @_deprecated("{text}.rix()")
    def rix(self, text: str) -> float:
        return self._score(text, "rix")

    @_deprecated("{text}.spache_readability()")
    def spache_readability(self, text: str, float_output: bool = True) -> float | int:
        score = self._score(text, "spache_readability")
        return score if float_output else int(score)

    @_deprecated("{text}.mcalpine_eflaw()")
    def mcalpine_eflaw(self, text: str) -> float:
        return self._score(text, "mcalpine_eflaw")

    @_deprecated("{text}.text_standard_range(), or text_standard() for a number,")
    def text_standard(self, text: str, float_output: bool = False) -> float | str:
        score = self._score(text, "text_standard")
        return score if float_output else self._text(text).text_standard_range()

    @_deprecated("{text}.reading_time, which is in milliseconds,")
    def reading_time(self, text: str, ms_per_char: float | None = None) -> float:
        """Reading time in seconds, as in 0.7."""
        parsed = self._text(text)
        milliseconds = (
            parsed.reading_time
            if ms_per_char is None
            else ms_per_char * parsed.character_count
        )
        return self._round(milliseconds / 1000)

    # Formulas for one language, whatever the current language is

    @_deprecated("textstat.es.Text(text).fernandez_huerta()")
    def fernandez_huerta(self, text: str) -> float:
        return self._score(text, "fernandez_huerta", lang="es")

    @_deprecated("textstat.es.Text(text).szigriszt_pazos()")
    def szigriszt_pazos(self, text: str) -> float:
        return self._score(text, "szigriszt_pazos", lang="es")

    @_deprecated("textstat.es.Text(text).gutierrez_polini()")
    def gutierrez_polini(self, text: str) -> float:
        return self._score(text, "gutierrez_polini", lang="es")

    @_deprecated("textstat.es.Text(text).crawford()")
    def crawford(self, text: str) -> float:
        return self._score(text, "crawford", lang="es")

    @_deprecated("textstat.it.Text(text).gulpease_index()")
    def gulpease_index(self, text: str) -> float:
        return self._score(text, "gulpease_index", lang="it")

    @_deprecated("textstat.de.Text(text).wiener_sachtextformel(variant)")
    def wiener_sachtextformel(self, text: str, variant: int) -> float:
        return self._score(text, "wiener_sachtextformel", variant, lang="de")

    @_deprecated("textstat.ar.Text(text).osman()")
    def osman(self, text: str) -> float:
        return self._score(text, "osman", lang="ar")

    @staticmethod
    def _arabic(text: str) -> Any:
        return importlib.import_module("textstat.ar").Text(text)

    @_deprecated("textstat.ar.Text(text).syllables")
    def count_arabic_syllables(self, text: str) -> int:
        return self._arabic(text).syllables

    @_deprecated("textstat.ar.Text(text).filter(textstat.ar.Word.length > 5)")
    def count_arabic_long_words(self, text: str) -> int:
        return len(self._arabic(text).filter(Word.length > 5))

    @_deprecated("textstat.ar.Text(text).filter(textstat.ar.Word.is_complex)")
    def count_complex_arabic_words(self, text: str) -> int:
        parsed = self._arabic(text)
        return len(parsed.filter(parsed.word_class.is_complex))

    @_deprecated("textstat.ar.Text(text).filter(textstat.ar.Word.is_faseeh)")
    def count_faseeh(self, text: str) -> int:
        parsed = self._arabic(text)
        return len(parsed.filter(parsed.word_class.is_faseeh))


textstat = textstatistics()


def __getattr__(name: str) -> Any:
    # `from textstat import textstat` was an object with the functions. Now it is this
    # module, so it needs to have them too.
    if name.startswith("_"):
        raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
    return getattr(textstat, name)
