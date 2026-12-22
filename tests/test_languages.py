"""What every language must do. See docs/languages.md."""

import importlib
import inspect
import random

import pytest

import textstat
from textstat import core

LANGUAGES = textstat.languages

# Not published, or without a known source. Explained in their docstrings.
UNCITED = {
    ("en", "text_standard"),
    ("hu", "flesch_reading_ease"),
    ("hu", "gunning_fog"),
}

FORMULAS = [
    (language, name)
    for language in LANGUAGES
    for name in importlib.import_module(f"textstat.{language}").Text.formulas()
]


@pytest.fixture(params=LANGUAGES)
def language(request):
    return importlib.import_module(f"textstat.{request.param}")


def text_class(language):
    return importlib.import_module(f"textstat.{language}").Text


def test_language_has_the_same_interface(language):
    assert issubclass(language.Text, core.Text)
    assert issubclass(language.Sentence, core.Sentence)
    assert issubclass(language.Word, core.Word)
    assert language.Text.word_class is language.Word
    assert language.Text.sentence_class is language.Sentence
    assert language.Sentence.word_class is language.Word
    assert {*language.__all__} == {"Text", "Sentence", "Word"}
    assert all(hasattr(language, name) for name in language.__all__)


def test_language_has_formulas(language):
    assert language.Text.formulas()


def test_core_has_no_formulas():
    assert core.Text.formulas() == []


@pytest.mark.parametrize("language,name", FORMULAS)
def test_formula_is_cited(language, name):
    formula = getattr(text_class(language), name)

    assert hasattr(formula, "cite") is ((language, name) not in UNCITED)


@pytest.mark.parametrize("language,name", FORMULAS)
def test_formula_is_documented(language, name):
    assert inspect.getdoc(getattr(text_class(language), name))


@pytest.mark.filterwarnings("ignore:SMOG was normed")
@pytest.mark.parametrize("language,name", FORMULAS)
def test_formula_of_degenerate_text(language, name):
    """Texts without words score 0.0, and no text raises an error."""
    for text in ["", " ", "\n", "...", "?!", "_"]:
        assert getattr(text_class(language)(text), name)() == 0.0

    for text in ["a", "3.5", "1.", "Hello", "Hello...", "ك", "日本語。", "' - '"]:
        score = getattr(text_class(language)(text), name)()
        assert isinstance(score, float)


@pytest.mark.filterwarnings("ignore:SMOG was normed")
@pytest.mark.parametrize("language,name", FORMULAS)
def test_formula_rounding(language, name):
    text = text_class(language)("One two three. Four five six seven.")
    score = getattr(text, name)()

    assert getattr(text, name)(rounding=1) == round(score, 1)


def test_words_of_sentences_are_words_of_text(language):
    """Splitting sentences must never split, lose or repeat a word."""
    generator = random.Random(0)
    parts = ["a", "B", "I", "Dr", "etc", "no", "é", "ك", "3", "10", "e.g", "p.m", "U.S"]
    parts += [".", ".", ".", "...", "?", "!", ",", "'", "’", '"', "-", "_", "(", ")"]
    parts += [" ", " ", " ", " ", "\n"]

    for _ in range(3000):
        text = language.Text("".join(generator.choices(parts, k=12)))
        words = [word.text for word in text.words]
        words_of_sentences = [w.text for s in text.sentences for w in s.words]

        assert words_of_sentences == words, repr(text.text)
        assert bool(text.sentences) == bool(words), repr(text.text)


@pytest.mark.parametrize(
    "language,words",
    [
        (
            "es",
            "ciudad 2 tío 2 país 2 huevo 2 aéreo 4 psiquiatría 4 muy 1 mayo 2 que 1",
        ),
        ("es", "guitarra 3 pingüino 3 leer 2 prohibir 3 y 1 baúl 2 Paraguay 3 queso 2"),
        (
            "it",
            "mio 2 qua 1 paese 3 gioia 2 aiuola 3 città 2 più 1 questo 2 famiglia 3",
        ),
        ("fr", "école 2 eau 1 chaque 1 les 1 idée 2 vie 1 voyage 2 amitié 3 naïf 2"),
        ("fr", "créer 2 européen 4 guerre 1 l'eau 1 aujourd’hui 3 très 1 poésie 3"),
        ("de", "Mädchen 2 Bauern 2 neue 2 Quelle 2 Theater 3 Universität 5 Aktion 3"),
        ("nl", "huis 1 mooie 2 nieuw 1 zeeën 2 kwaliteit 3 ijs 1 goedemorgen 4"),
        ("pl", "wiatr 1 historia 3 nauka 3 autor 2 szczęście 2 dziecko 2"),
        ("ru", "молоко 3 здравствуйте 3 я 1 Россия 3 ёлка 2 в 1"),
        ("hu", "magyar 2 köszönöm 3 egészségedre 5 autó 3 ház 1"),
        ("ar", "كَتَبَ 3 كِتَاب 3 مُحَمَّد 5 كتب 3"),
    ],
)
def test_syllables(language, words):
    word_class = text_class(language).word_class
    words = words.split()
    expected = {word: int(count) for word, count in zip(words[::2], words[1::2])}

    assert {word: word_class(word).syllables for word in expected} == expected


@pytest.mark.parametrize(
    "language,text,sentences",
    [
        ("de", "Das ist z.B. Herr Dr. Müller. Er kommt am 3. Mai.", 2),
        ("es", "El Sr. García llegó. ¿Qué quiere? Nada.", 3),
        ("fr", "M. Dupont est là. « Bonjour ! »", 2),
        ("it", "Il sig. Rossi legge. Poi dorme.", 2),
        ("nl", "Dhr. Jansen slaapt. Hij droomt.", 2),
        ("pl", "To jest np. Kraków. Lubię go.", 2),
        ("ru", "Это г-н Иванов и т.д. и т.п. Он спит.", 2),
        ("hu", "Ez dr. Kovács. Alszik.", 2),
        ("ar", "هل قرأت؟ نعم.", 2),
    ],
)
def test_sentences(language, text, sentences):
    assert text_class(language)(text).sentence_count == sentences


def test_wiener_sachtextformel_variants():
    text = text_class("de")("Der geduldige Mann wohnt hier.")
    # 1 of 5 words has 3 syllables, and more than 6 letters
    ms, sl, iw, es = 20, 5, 20, 80

    assert [text.wiener_sachtextformel(variant) for variant in (1, 2, 3, 4)] == [
        pytest.approx(0.1935 * ms + 0.1672 * sl + 0.1297 * iw - 0.0327 * es - 0.875),
        pytest.approx(0.2007 * ms + 0.1682 * sl + 0.1373 * iw - 2.779),
        pytest.approx(0.2963 * ms + 0.1905 * sl - 1.1144),
        pytest.approx(0.2744 * ms + 0.2656 * sl - 1.693),
    ]
    with pytest.raises(ValueError, match="variant"):
        text.wiener_sachtextformel(5)


def test_spanish_difficult_words():
    text = text_class("es")("La casa tiene 3 zarrapastrosos.")

    assert text.difficult_words == ["zarrapastrosos"]
    assert text.sentences[0].difficult_words == ["zarrapastrosos"]
