# Textstat

_Textstat is an easy to use Python library that analyzes text to provide detailed statistics, readability scores, and complexity metrics. Perfect for content analysis, education, and natural language processing._

[![GitHub Workflow Status (main)](https://img.shields.io/github/actions/workflow/status/textstat/textstat/test.yml?branch=main&label=main&logo=github&logoColor=white)](https://github.com/textstat/textstat/actions/workflows/test.yml)
[![License](https://img.shields.io/github/license/textstat/textstat)](https://github.com/textstat/textstat/blob/main/LICENSE)
[![PyPI version](https://img.shields.io/pypi/v/textstat.svg)](https://pypi.org/project/textstat/)
[![PyPI - Downloads](https://img.shields.io/pypi/dm/textstat?logo=pypi&logoColor=white)](https://pypistats.org/packages/textstat)

<p>
  <p align="center">
    <img width="100%" src=".github/splash.png">
  </p>
  <p align="right">
    <sup>Photo by <a href="https://unsplash.com/@impatrickt">Patrick Tomasso</a>
    on <a href="https://unsplash.com/images/things/book">Unsplash</a></sup>
  </p>
</p>



## Usage

```python
>>> import textstat

>>> text = textstat.Text(
...     "Alice was beginning to get very tired of sitting by her sister on the "
...     "bank, and of having nothing to do: once or twice she had peeped into "
...     "the book her sister was reading, but it had no pictures or "
...     "conversations in it, “and what is the use of a book,” thought Alice "
...     "“without pictures or conversations?”"
... )

>>> text.word_count
57

>>> text.flesch_reading_ease(rounding=1)
33.2

>>> text.stats()
{'words': 57, 'letters': 236, 'characters': 246, 'sentences': 1}

```

Load a text from a file with `textstat.Text.load("alice.txt")`. If you don't have a text at
hand, use the start of *Alice's Adventures in Wonderland*:

```python
>>> textstat.Text.from_example().word_count
253

```

### Scores

Every formula is a method of the text. `scores` calculates all of them:

```python
>>> text.lix(rounding=1)
74.5

>>> text.text_standard_range()
'7th and 8th grade'

>>> sorted(text.scores())
['automated_readability_index', 'coleman_liau_index', 'dale_chall_readability_score',
'flesch_kincaid_grade', 'flesch_reading_ease', 'gunning_fog', 'linsear_write_formula',
'lix', 'mcalpine_eflaw', 'new_dale_chall_readability_score', 'rix', 'smog',
'smog_grade', 'spache_readability', 'text_standard']

```

[docs/formulas.md](https://github.com/textstat/textstat/blob/main/docs/formulas.md)
explains what the scores mean.

### Words and sentences

A text has `words` and `sentences`, which have statistics of their own. Find the ones
that you are looking for with `filter`:

```python
>>> from textstat import Sentence, Word

>>> text.words[0].syllables
2

>>> text.filter(Word.length >= 10)
[Word('conversations'), Word('conversations')]

>>> text.filter(Sentence.length > 50) == text.sentences
True

>>> text.polysyllables
[Word('beginning'), Word('conversations'), Word('conversations')]

>>> text.difficult_words
[Word('Alice'), Word('conversations'), Word('Alice'), Word('conversations')]

```

Combine conditions with `&` (and), `|` (or) and `~` (not). Put each comparison in
parentheses:

```python
>>> text.filter((Word.length > 7) & ~Word.is_difficult)
[Word('beginning'), Word('pictures'), Word('pictures')]

```

Use `avg` to make your own statistics:

```python
>>> text.avg("syllables", per="words")
1.368421052631579

```

### Languages

`textstat.Text` is for English. Every other language has the same classes, and the
formulas that were designed for it:

```python
>>> cuento = textstat.es.Text("Tenía un caballo flaco y un perro corredor.")

>>> cuento.fernandez_huerta(rounding=1)
78.7

>>> textstat.languages
('ar', 'de', 'en', 'es', 'fr', 'hu', 'it', 'nl', 'pl', 'ru')

```

### Citations

Formulas know which paper they come from:

```python
>>> print(textstat.Text.flesch_reading_ease.cite("apa"))
Flesch, R. (1948). A new readability yardstick. Journal of Applied Psychology, 32(3), 221-233. https://doi.org/10.1037/h0057532

>>> textstat.Text.flesch_reading_ease.citation.url
'https://doi.org/10.1037/h0057532'

```

The other styles are `harvard`, `mla`, `chicago` and `bibtex`.

### Make it your own

Any part can be replaced by subclassing. For example, to count syllables with something
else:

```python
>>> class MyWord(textstat.Word):
...     syllable_counter = lambda word: 1

>>> class MyText(textstat.Text):
...     word_class = MyWord

>>> MyText("Alice was beginning").syllables
3

```

[docs/customising.md](https://github.com/textstat/textstat/blob/main/docs/customising.md)
explains how to replace other parts, write a formula, or add a language.

### Command line

```
$ textstat alice.txt
alice.txt
Word count: 57
Sentence count: 1
...

$ textstat alice.txt --formula lix --json
$ textstat cuento.txt --lang es
$ textstat --cite bibtex --formula smog
```

## Installation

`textstat` is available on [PyPi](https://pypi.org/project/textstat/) and [Conda Forge](https://anaconda.org/conda-forge/textstat).

```
pip install textstat
```

```
conda install textstat
```

`textstat` has no dependencies, and needs Python 3.11 or newer.

If you are upgrading from 0.7, see the
[migration guide](https://github.com/textstat/textstat/blob/main/docs/migration.md).

## Licence

MIT. The syllable counts of English words are derived from the
[CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict), under
[its own licence](https://github.com/textstat/textstat/blob/main/textstat/en/resources/syllables.LICENSE).
