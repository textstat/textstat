"""What `import textstat` gives."""

import subprocess
import sys

import pytest

import textstat


def test_default_language_is_english():
    assert textstat.Text is textstat.en.Text
    assert textstat.Word is textstat.en.Word


def test_languages_need_no_other_import():
    code = "import textstat; print(textstat.es.Text('Hola.').fernandez_huerta())"

    # In a new process, because other tests import the languages
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr


def test_languages_are_complete():
    package = textstat.__path__[0]
    code = "import pkgutil; print(*(m.name for m in pkgutil.iter_modules([%r])))"
    modules = subprocess.run(
        [sys.executable, "-c", code % package], capture_output=True, text=True
    ).stdout.split()

    assert {*textstat.languages} == {name for name in modules if len(name) == 2}


def test_star_import_and_dir():
    namespace = {}
    exec("from textstat import *", namespace)

    assert {"Text", "Sentence", "Word", "es"} <= {*namespace}
    assert {"Text", "es"} <= {*dir(textstat)}


@pytest.mark.parametrize(
    "name,hint",
    [
        ("flesch_reading_ease", "textstat.Text(...).flesch_reading_ease()"),
        ("sentence_count", "textstat.Text(...).sentence_count`"),
        ("smog_index", "textstat.Text(...).smog()"),
        ("set_lang", "textstat.es.Text(...)"),
        ("osman", "textstat.ar.Text(...).osman()"),
    ],
)
def test_functions_of_old_versions_point_to_the_new_ones(name, hint):
    with pytest.raises(AttributeError) as error:
        getattr(textstat, name)

    assert hint in str(error.value)


def test_unknown_attribute_has_no_hint():
    with pytest.raises(AttributeError, match="has no attribute 'foo'$"):
        textstat.foo


@pytest.mark.parametrize("value", [None, b"bytes", 3])
def test_text_must_be_a_string(value):
    with pytest.raises(TypeError, match="needs a string.*Text.load"):
        textstat.Text(value)


@pytest.mark.filterwarnings("ignore:SMOG was normed")
def test_scores():
    text = textstat.Text("The cat sat on the mat. It was happy.")

    assert [*text.scores()] == text.formulas()
    assert text.scores()["lix"] == text.lix()
    assert text.scores(rounding=1)["lix"] == round(text.lix(), 1)
