"""Test the counters and formulas against texts with verified counts.

See tests/README.md for how this works, and how to add a text.
"""

import importlib
from math import sqrt

import pytest
from conftest import load_texts

import textstat

# These aren't formulas over the counts of one text, and have their own tests.
OTHER_TESTS = {"text_standard"}


class Counts:
    """The verified counts of a text, with the ratios that most formulas use."""

    words: int
    sentences: int
    syllables: int

    def __init__(self, statistics: dict):
        self.__dict__.update(statistics)

    @property
    def words_per_sentence(self):
        return self.words / self.sentences

    @property
    def syllables_per_word(self):
        return self.syllables / self.words

    def percent(self, name: str):
        return 100 * getattr(self, name) / self.words


def flesch(base, sentence_length, syllables):
    return lambda c: (
        base - sentence_length * c.words_per_sentence - syllables * c.syllables_per_word
    )


def fog(complex_words):
    return lambda c: 0.4 * (c.words_per_sentence + c.percent(complex_words))


def linsear_write(c):
    words = min(c.words, 100)
    hard = c.first_100_words_polysyllables
    score = ((words - hard) + 3 * hard) / c.first_100_words_sentences
    return score / 2 if score > 20 else score / 2 - 1


def dale_chall(c):
    difficult = c.percent("difficult_words")
    adjustment = 3.6365 if difficult > 5 else 0
    return 0.1579 * difficult + 0.0496 * c.words_per_sentence + adjustment


def wiener_sachtextformel(c):
    return (
        0.1935 * c.percent("polysyllables")
        + 0.1672 * c.words_per_sentence
        + 0.1297 * c.percent("long_words")
        - 0.0327 * c.percent("monosyllables")
        - 0.875
    )


def osman(c):
    hard = c.words_over_5_letters + c.syllables + c.complex_words + c.faseeh_words
    return 200.791 - 1.015 * c.words_per_sentence - 24.181 * hard / c.words


LIX = {
    "lix": lambda c: c.words_per_sentence + c.percent("long_words"),
    "rix": lambda c: c.long_words / c.sentences,
}

# Each published formula, written out again from the paper. Don't use textstat here:
# these must not depend on the code that they test.
FORMULAS = {
    "en": {
        **LIX,
        "flesch_reading_ease": flesch(206.835, 1.015, 84.6),
        "flesch_kincaid_grade": lambda c: (
            0.39 * c.words_per_sentence + 11.8 * c.syllables_per_word - 15.59
        ),
        "smog": lambda c: 1.043 * sqrt(c.polysyllables * 30 / c.sentences) + 3.1291,
        "smog_grade": lambda c: 3 + sqrt(c.polysyllables * 30 / c.sentences),
        "coleman_liau_index": lambda c: (
            0.0588 * 100 * c.letters / c.words - 29.6 * c.sentences / c.words - 15.8
        ),
        "automated_readability_index": lambda c: (
            4.71 * c.characters / c.words + 0.5 * c.words_per_sentence - 21.43
        ),
        "linsear_write_formula": linsear_write,
        "dale_chall_readability_score": dale_chall,
        "new_dale_chall_readability_score": lambda c: (
            64 - 0.95 * c.percent("difficult_words") - 0.69 * c.words_per_sentence
        ),
        "gunning_fog": fog("complex_words"),
        "spache_readability": lambda c: (
            0.141 * c.words_per_sentence
            + 0.086 * c.percent("spache_difficult_words")
            + 0.839
        ),
        "mcalpine_eflaw": lambda c: (c.words + c.miniwords) / c.sentences,
    },
    "es": {
        **LIX,
        "fernandez_huerta": flesch(206.84, 1.02, 60),
        "flesch_reading_ease": flesch(206.84, 1.02, 60),
        "szigriszt_pazos": flesch(206.835, 1, 62.3),
        "gutierrez_polini": lambda c: (
            95.2 - 9.7 * c.letters / c.words - 0.35 * c.words_per_sentence
        ),
        "crawford": lambda c: (
            -0.205 * c.percent("sentences") + 0.049 * c.percent("syllables") - 3.407
        ),
    },
    "de": {
        **LIX,
        "flesch_reading_ease": flesch(180, 1, 58.5),
        "wiener_sachtextformel": wiener_sachtextformel,
    },
    "fr": {**LIX, "flesch_reading_ease": flesch(207, 1.015, 73.6)},
    "it": {
        **LIX,
        "flesch_reading_ease": flesch(217, 1.3, 60),
        "gulpease_index": lambda c: 89 + (300 * c.sentences - 10 * c.letters) / c.words,
    },
    "nl": {**LIX, "flesch_reading_ease": flesch(206.84, 0.93, 77)},
    "pl": {**LIX, "gunning_fog": fog("words_over_3_syllables")},
    "ru": {**LIX, "flesch_reading_ease": flesch(206.835, 1.3, 60.1)},
    "hu": {
        **LIX,
        "flesch_reading_ease": flesch(206.835, 1.015, 58.5),
        "gunning_fog": fog("words_over_4_syllables"),
    },
    "ar": {"osman": osman},
}


def make_text(case):
    return importlib.import_module(f"textstat.{case['language']}").Text(case["text"])


@pytest.mark.parametrize("case", load_texts())
def test_counts(case):
    """If this fails, something is counted wrong."""
    text = make_text(case)

    # Counts such as `first_100_words_sentences` are only used by one formula
    names = [name for name in case["statistics"] if hasattr(type(text), name)]
    assert {"words", "letters", "characters", "sentences", "syllables"} <= {*names}

    counts = {name: text.avg(name) for name in names}
    assert counts == {name: case["statistics"][name] for name in names}


@pytest.mark.parametrize(
    "case", [text for text in load_texts() if "syllables" in text.values[0]]
)
def test_word_syllables(case):
    """If this fails, the syllables of these words are counted wrong."""
    expected = case["syllables"]
    actual = {word.text: word.syllables for word in make_text(case).words}
    listed = {word.lower() for word in expected}

    assert {word: actual[word] for word in expected} == expected
    assert {w: n for w, n in actual.items() if n > 1 and w.lower() not in listed} == {}


@pytest.mark.filterwarnings("ignore:SMOG was normed")
@pytest.mark.parametrize("case", load_texts())
def test_formulas(case):
    """If this fails and `test_counts` passes, the formula itself is wrong."""
    text = make_text(case)
    counts = Counts(case["statistics"])

    expected = {
        name: calculate(counts)
        for name, calculate in FORMULAS[case["language"]].items()
    }
    actual = {name: getattr(text, name)() for name in expected}

    assert actual == pytest.approx(expected, abs=1e-6)


@pytest.mark.parametrize("language", textstat.languages)
def test_every_formula_is_tested(language):
    text_class = importlib.import_module(f"textstat.{language}").Text

    assert {*text_class.formulas()} - OTHER_TESTS == {*FORMULAS[language]}
    assert load_texts(f"{language}/*.toml"), f"tests/texts/{language} has no texts"
