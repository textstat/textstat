# Customising textstat

textstat has three layers:

- **Core** (`textstat.core`) splits texts into sentences and words, and counts things. It
  has no formulas, and doesn't know about any language.
- **Languages** (`textstat.en`, `textstat.es`, ...) subclass core. They add what is
  specific to the language: how to count syllables, abbreviations, and formulas.
- **The library and command line** (`import textstat`, `textstat`) expose the languages.

Every part can be replaced by subclassing, whether you want to change one detail or add a
language.

## Replace a part

| To change | Set or override | On |
| --- | --- | --- |
| how syllables are counted | `syllable_counter` | `Word` |
| what a word is | `regex`, or `find_all` for more than a regex | `Word` |
| what a sentence is | `find_all`, or `is_boundary` for one decision | `Sentence` |
| which abbreviations are known | `abbreviations`, `final_abbreviations`, `numeric_abbreviations` | `Sentence` |
| which classes are used | `word_class`, `sentence_class` | `Text` |

A text passes its `word_class` on to its sentences, so set it in one place.

```python
>>> import textstat

>>> class Sentence(textstat.Sentence):
...     abbreviations = textstat.Sentence.abbreviations | {"approx"}

>>> class Text(textstat.Text):
...     sentence_class = Sentence

>>> Text("It takes approx. Five hours.").sentence_count
1

```

`syllable_counter` is a function that takes a word and returns a number. The word is
lowercase, has no hyphens, and only has straight apostrophes.

## Add a property to words

Decorate it with `filterableproperty` to use it in `filter`:

```python
>>> from textstat.properties import filterableproperty

>>> class Word(textstat.Word):
...     @filterableproperty
...     def is_shouted(self):
...         return self.length > 1 and self.text.isupper()

>>> class Text(textstat.Text):
...     word_class = Word

>>> Text("Do NOT press that BUTTON.").filter(Word.is_shouted)
[Word('NOT'), Word('BUTTON')]

```

## Write a formula

Decorate a method with `@formula`. Then a text without words scores 0.0, so there is no
need to check for division by zero. It also adds the `rounding` argument, and includes the
formula in `scores()` and `formulas()`.

Add `@citeable` above it if the formula is published.

```python
>>> from textstat.citation import JournalSource, citeable
>>> from textstat.formula import formula

>>> class Text(textstat.Text):
...     @citeable(
...         authors=["Doe, J."],
...         title="Counting long words",
...         year=2026,
...         source=JournalSource(name="Journal of Examples", volume=1),
...     )
...     @formula
...     def long_word_score(self) -> float:
...         """The percentage of long words."""
...         return 100 * self.avg("long_words", per="words")

>>> Text("Some extraordinary words here.").long_word_score()
25.0
>>> Text("").long_word_score()
0.0
>>> Text.long_word_score.cite()
"Doe, J. (2026). 'Counting long words'. Journal of Examples, 1."

```

## Add a language

A language is a package with a `Word`, `Sentence` and `Text` class. This is a complete one:

```python
>>> from textstat import core
>>> from textstat.core.syllables import count_nuclei

>>> class Word(core.Word):
...     """An Esperanto word."""
...     syllable_counter = staticmethod(count_nuclei("[aeiou]"))

>>> class Sentence(core.Sentence):
...     """An Esperanto sentence."""
...     word_class = Word
...     abbreviations = frozenset(["s-ro", "d-ro"])
...     final_abbreviations = frozenset(["ktp"])

>>> class Text(core.mixins.Lix, core.Text):
...     """An Esperanto text."""
...     sentence_class = Sentence
...     word_class = Word

>>> text = Text("S-ro Zamenhof kreis Esperanton. Li estis kuracisto.")
>>> text.sentence_count, text.syllables
(2, 18)

```

To add it to textstat:

1. **Package.** Add a folder `textstat/<code>/`, with the two-letter ISO 639-1 code. Every
   language has the same files, such as `textstat/fr/`: `word.py`, `sentence.py`, `text.py`,
   and an `__init__.py` that exports the three classes. Add the code to `languages` and
   `__all__` in `textstat/__init__.py`.
2. **Syllables.** `count_nuclei` counts matches of a pattern for one vowel sound. That is
   enough for a language that is spelled as it is spoken. Put longer matches first, such
   as `"ai|[aeiou]"`. If spelling and sound differ, write a function, like
   `textstat/fr/word.py`.
3. **Formulas.** Only add formulas that were designed for the language, or adapted to it,
   and cite the paper. The coefficients of an English formula don't give a meaningful score
   for another language. Set `language` in `@citeable` if the title of the paper isn't
   English. If a formula is an adaptation of the Flesch reading ease, name it
   `flesch_reading_ease`. Add `core.mixins.Lix` if LIX suits the language.
4. **Tests.** Add a text with verified counts to `tests/texts/<code>/`, and the formulas to
   `tests/test_verified_texts.py`. See `tests/README.md`. Add some words to
   `test_syllables` in `tests/test_languages.py`.

The tests in `test_languages.py` check the rest for every language: that formulas are
cited and documented, and that no text raises an error.
