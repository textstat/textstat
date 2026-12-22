"""The functions of textstat 0.7."""

import inspect
import subprocess
import sys
import warnings

import pytest

import textstat
from textstat.textstat import textstatistics

TEXT = "The enchantress can't sleep. A well-known beautiful cat didn't care at all."

# Every public function of 0.7.13, with its arguments
SIGNATURES = {
    "automated_readability_index": "text",
    "avg_character_per_word": "text",
    "avg_letter_per_word": "text",
    "avg_sentence_length": "text",
    "avg_sentence_per_word": "text",
    "avg_syllables_per_word": "text interval",
    "char_count": "text ignore_spaces",
    "coleman_liau_index": "text",
    "count_arabic_long_words": "text",
    "count_arabic_syllables": "text",
    "count_complex_arabic_words": "text",
    "count_faseeh": "text",
    "crawford": "text",
    "dale_chall_readability_score": "text",
    "dale_chall_readability_score_v2": "text",
    "difficult_words": "text syllable_threshold unique",
    "difficult_words_list": "text syllable_threshold unique",
    "fernandez_huerta": "text",
    "flesch_kincaid_grade": "text",
    "flesch_reading_ease": "text",
    "gulpease_index": "text",
    "gunning_fog": "text",
    "gutierrez_polini": "text",
    "is_difficult_word": "word syllable_threshold",
    "is_easy_word": "word syllable_threshold",
    "letter_count": "text ignore_spaces",
    "lexicon_count": "text removepunct split_contractions split_hyphens",
    "linsear_write_formula": "text strict_lower strict_upper",
    "lix": "text",
    "long_word_count": "text threshold",
    "mcalpine_eflaw": "text",
    "miniword_count": "text max_size",
    "monosyllabcount": "text",
    "osman": "text",
    "polysyllabcount": "text",
    "reading_time": "text ms_per_char",
    "remove_punctuation": "text",
    "rix": "text",
    "sentence_count": "text",
    "set_lang": "lang",
    "set_rm_apostrophe": "rm_apostrophe",
    "set_rounding": "rounding points",
    "set_rounding_points": "points",
    "smog_index": "text",
    "spache_readability": "text float_output",
    "syllable_count": "text lang",
    "szigriszt_pazos": "text",
    "text_standard": "text float_output",
    "wiener_sachtextformel": "text variant",
    "words_per_sentence": "text",
}

pytestmark = [
    pytest.mark.filterwarnings("ignore::DeprecationWarning"),
    pytest.mark.filterwarnings("ignore:SMOG was normed"),
]


@pytest.fixture(autouse=True)
def reset_settings():
    yield
    textstat.set_lang("en_US")
    textstat.set_rounding_points(None)
    textstat.set_rm_apostrophe(True)


@pytest.mark.parametrize("name", SIGNATURES)
def test_function_has_the_same_arguments(name):
    parameters = inspect.signature(getattr(textstat, name)).parameters

    assert [*parameters] == SIGNATURES[name].split()


def test_there_are_no_other_functions():
    assert {n for n in dir(textstatistics) if not n.startswith("_")} == {*SIGNATURES}


@pytest.mark.parametrize("name", SIGNATURES)
def test_function_warns(name):
    arguments = {
        "set_lang": ["en"],
        "set_rounding": [False],
        "set_rounding_points": [None],
        "wiener_sachtextformel": [TEXT, 1],
    }.get(name, [TEXT])

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        getattr(textstat, name)(*arguments)

    deprecations = [w for w in caught if w.category is DeprecationWarning]
    assert len(deprecations) == 1
    assert f"textstat.{name}() is deprecated" in str(deprecations[0].message)
    assert deprecations[0].filename == __file__


def test_warning_has_the_current_language():
    textstat.set_lang("de")

    with pytest.warns(DeprecationWarning, match=r"Use textstat\.de\.Text\(text\)\.lix"):
        textstat.lix(TEXT)


@pytest.mark.parametrize(
    "imports,call",
    [
        ("import textstat", "textstat.lix"),
        ("from textstat import textstat", "textstat.lix"),
        ("from textstat import lix", "lix"),
        ("from textstat.textstat import textstat", "textstat.lix"),
        ("from textstat.textstat import textstatistics", "textstatistics().lix"),
        (
            "from textstat.textstat import textstatistics; from textstat import textstat",
            "textstat.lix",
        ),
    ],
)
def test_imports(imports, call):
    result = subprocess.run(
        [sys.executable, "-c", f"{imports}; print({call}('One two.'))"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.stdout.strip() == "2.0", result.stderr


@pytest.mark.parametrize("name", textstat.Text.formulas())
def test_formulas_give_the_new_score(name):
    old_name = {"smog": "smog_index", "smog_grade": None}.get(name, name)
    if name == "text_standard":
        text = textstat.Text(TEXT)
        assert textstat.text_standard(TEXT) == text.text_standard_range()
        assert textstat.text_standard(TEXT, float_output=True) == text.text_standard()
    elif old_name in SIGNATURES:
        expected = getattr(textstat.Text(TEXT), name)()
        assert getattr(textstat, old_name)(TEXT) == expected


@pytest.mark.parametrize(
    "call,expected",
    [
        (lambda: textstat.lexicon_count(TEXT), 12),
        (lambda: textstat.lexicon_count("a - b"), 2),
        (lambda: textstat.lexicon_count("a - b", removepunct=False), 3),
        (lambda: textstat.lexicon_count(TEXT, split_contractions=True), 14),
        (lambda: textstat.lexicon_count(TEXT, split_hyphens=True), 13),
        (lambda: textstat.char_count("a b."), 3),
        (lambda: textstat.char_count("a b.", ignore_spaces=False), 4),
        (lambda: textstat.letter_count("a b."), 2),
        (lambda: textstat.sentence_count(TEXT), 2),
        (lambda: textstat.syllable_count("Hello world"), 3),
        (lambda: textstat.miniword_count("a bc def ghij"), 3),
        (lambda: textstat.miniword_count("a bc def ghij", max_size=2), 2),
        (lambda: textstat.long_word_count("a bc def ghij", threshold=2), 2),
        (lambda: textstat.polysyllabcount(TEXT), 2),
        (lambda: textstat.monosyllabcount("Hello world"), 1),
        (lambda: textstat.avg_sentence_length(TEXT), 6),
        (lambda: textstat.words_per_sentence(TEXT), 6),
        (lambda: textstat.avg_syllables_per_word("Hello world"), 1.5),
        (lambda: textstat.avg_syllables_per_word("Hello world", 100), 150),
        (lambda: textstat.avg_letter_per_word("a bcd."), 2),
        (lambda: textstat.avg_character_per_word("a bcd."), 2.5),
        (lambda: textstat.avg_sentence_per_word("a bcd."), 0.5),
        (lambda: textstat.difficult_words_list(TEXT + TEXT), ["enchantress"]),
        (lambda: textstat.difficult_words(TEXT + TEXT), 1),
        (lambda: textstat.difficult_words(TEXT + TEXT, unique=False), 2),
        (lambda: textstat.difficult_words(TEXT, syllable_threshold=4), 0),
        (lambda: textstat.is_difficult_word("enchantress"), True),
        (lambda: textstat.is_easy_word("enchantress"), False),
        (lambda: textstat.is_easy_word("cat"), True),
        (lambda: textstat.is_easy_word("two words"), False),
        (lambda: textstat.is_difficult_word("two words"), False),
        (lambda: textstat.linsear_write_formula("A cat. " * 10, strict_lower=True), 0),
        (lambda: textstat.linsear_write_formula("A cat. " * 100, True, False), 0),
        (lambda: textstat.linsear_write_formula("", strict_upper=False), 0),
        (lambda: textstat.spache_readability(TEXT, float_output=False), 4),
        (lambda: textstat.reading_time("abcd efgh ij", ms_per_char=100), 1),
        (lambda: textstat.remove_punctuation("I can't, 'ok'?"), "I cant ok"),
        (lambda: textstat.count_arabic_syllables("كَتَبَ"), 3),
        (lambda: textstat.count_arabic_long_words("مُسْتَخْدَمُونَ كَتَبَ"), 1),
        (lambda: textstat.count_complex_arabic_words("مُسْتَخْدَمُونَ كَتَبَ"), 1),
        (lambda: textstat.count_faseeh("مُسْتَخْدَمُونَ كَتَبَ"), 1),
    ],
)
def test_results(call, expected):
    assert call() == expected


def test_reading_time_is_in_seconds():
    assert textstat.reading_time(TEXT) == textstat.Text(TEXT).reading_time / 1000


def test_remove_punctuation_keeping_apostrophes():
    textstat.set_rm_apostrophe(False)

    assert textstat.remove_punctuation("I can't, 'ok'?") == "I can't ok"


def test_rounding():
    score = textstat.lix(TEXT)

    textstat.set_rounding_points(0)
    assert textstat.lix(TEXT) == round(score, 0)
    textstat.set_rounding(True, 1)
    assert textstat.lix(TEXT) == round(score, 1)
    textstat.set_rounding(False)
    assert textstat.lix(TEXT) == score


def test_language():
    text = "Tenía un caballo flaco."
    textstat.set_lang("es_ES")

    assert textstat.syllable_count(text) == 9
    assert (
        textstat.flesch_reading_ease(text)
        == textstat.es.Text(text).flesch_reading_ease()
    )


@pytest.mark.parametrize("language", [n for n in textstat.languages if n != "en"])
def test_english_formula_for_other_language_warns(language):
    """0.7 did this without a warning."""
    text = "Uno, due e trentatré. Cinque."
    textstat.set_lang(language)

    for name in [
        "flesch_kincaid_grade",
        "smog_index",
        "dale_chall_readability_score",
        "text_standard",
        "mcalpine_eflaw",
    ]:
        with pytest.warns(UserWarning, match=f"for '{language}'.*English") as caught:
            getattr(textstat, name)(text)

        assert {w.filename for w in caught if "English" in str(w.message)} == {__file__}


def test_formulas_of_one_language_ignore_the_current_language(recwarn):
    warnings.simplefilter("error", UserWarning)

    assert textstat.crawford(TEXT) == textstat.es.Text(TEXT).crawford()
    assert textstat.gulpease_index(TEXT) == textstat.it.Text(TEXT).gulpease_index()
    assert textstat.osman(TEXT) == textstat.ar.Text(TEXT).osman()
    assert textstat.wiener_sachtextformel(TEXT, 2) == textstat.de.Text(
        TEXT
    ).wiener_sachtextformel(2)


def test_unsupported_language():
    with pytest.raises(ValueError, match="Unsupported language 'tlh'"):
        textstat.set_lang("tlh")


def test_deprecated_functions_are_not_advertised():
    assert not {*SIGNATURES} & {*dir(textstat)}


def test_difficult_words_of_other_language_warns():
    textstat.set_lang("es")

    for name in ["difficult_words", "difficult_words_list", "is_difficult_word"]:
        with pytest.warns(UserWarning, match="no list of easy words") as caught:
            getattr(textstat, name)("gato")

        assert {w.filename for w in caught} == {__file__}
