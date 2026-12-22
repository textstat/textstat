import pytest

from textstat import core


@pytest.fixture
def example_sentence():
    return "when suddenly a White Rabbit with pink eyes ran close by her"


def test_words_greater_than_six_letters(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.length > 6)

    assert words == [
        "suddenly",
    ]


def test_words_less_than_six_letters(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.length < 6)

    assert words == [
        "when",
        "a",
        "White",
        "with",
        "pink",
        "eyes",
        "ran",
        "close",
        "by",
        "her",
    ]


def test_words_less_than_or_equal_six_letters(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.length <= 6)

    assert words == [
        "when",
        "a",
        "White",
        "Rabbit",
        "with",
        "pink",
        "eyes",
        "ran",
        "close",
        "by",
        "her",
    ]


def test_words_greater_than_or_equal_six_letters(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.length >= 6)

    assert words == [
        "suddenly",
        "Rabbit",
    ]


def test_words_contain_ly(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.text.contains("en"))

    assert words == ["when", "suddenly"]


def test_words_startswith_w(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.text.startswith("w"))

    assert words == ["when", "with"]


def test_words_endswith_ly(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.text.endswith("ly"))

    assert words == ["suddenly"]


def test_words_equality(example_sentence):
    text = core.Text(example_sentence)

    words = text.filter(core.Word.text == "suddenly")

    assert words == ["suddenly"]


def test_sentences_greater_than_four_words():
    text = core.Text(
        "Welcome to the Carpathians. I am anxiously expecting you. Sleep well to-night."
    )

    sentences = text.filter(core.Sentence.length > 4)

    assert sentences == ["I am anxiously expecting you."]


def test_sentences_ends_with_you():
    text = core.Text(
        "Welcome to the Carpathians. I am anxiously expecting you. Sleep well to-night."
    )

    sentences = text.filter(core.Sentence.text.endswith("you."))

    assert sentences == ["I am anxiously expecting you."]


def test_words_inequality():
    text = core.Text("one two one")

    assert text.filter(core.Word.text != "one") == ["two"]


def test_filter_by_property():
    text = core.Text("one 2 three")

    assert text.filter(core.Word.length) == ["one", "three"]


def test_filter_by_derived_property():
    text = core.Text("One two. Three.")

    assert text.filter(core.Sentence.word_count == 1) == ["Three."]


def test_sentences_of_a_sentence():
    with pytest.raises(TypeError, match="Sentence has no sentences"):
        core.Sentence("One two.").filter(core.Sentence.length > 1)


def test_words_have_no_setter():
    with pytest.raises(AttributeError, match="can't set attribute 'words'"):
        core.Text("One").words = []


def test_combine_conditions():
    text = core.Text("one three seventeen a")
    long, short = core.Word.length > 5, core.Word.length < 3

    assert text.filter((core.Word.length > 1) & (core.Word.length < 6)) == [
        "one",
        "three",
    ]
    assert text.filter(long | short) == ["seventeen", "a"]
    assert text.filter(~long) == ["one", "three", "a"]
    assert text.filter(~(long | short) & core.Word.text.contains("o")) == ["one"]


def test_combine_properties_without_comparison():
    text = core.Text("one 2 three")

    assert text.filter(~core.Word.length) == ["2"]
    assert text.filter(core.Word.length & core.Word.text.startswith("t")) == ["three"]


@pytest.mark.parametrize(
    "combine",
    [
        lambda length: (length > 1) and (length < 6),
        lambda length: (length > 1) or (length < 6),
        lambda length: not length > 1,
        lambda length: 1 < length < 6,
        lambda length: length and (length < 6),
    ],
)
def test_python_keywords_cannot_combine_conditions(combine):
    with pytest.raises(TypeError, match="use & | ~ instead"):
        combine(core.Word.length)


def test_combine_words_with_sentences():
    with pytest.raises(TypeError, match="condition on words with one on sentences"):
        _ = (core.Word.length > 1) & (core.Sentence.length > 1)  # ty: ignore[unsupported-operator]


def test_combine_with_something_else():
    with pytest.raises(TypeError, match="unsupported operand"):
        _ = (core.Word.length > 1) & 6  # ty: ignore[unsupported-operator]


def test_filter_needs_a_condition():
    with pytest.raises(TypeError, match="needs a condition.*not 'length'"):
        core.Text("One").filter("length")  # ty: ignore[invalid-argument-type]
