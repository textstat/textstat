# Migrating from 0.7 to 1.0

Version 1.0 is a rewrite. Instead of functions that take a string, there is a `Text` with
everything on it:

```python
# 0.7
import textstat

textstat.flesch_reading_ease(my_string)
textstat.lexicon_count(my_string)

# 1.0
import textstat

text = textstat.Text(my_string)
text.flesch_reading_ease()
text.word_count
```

The old functions still work, and so does `from textstat import textstat`. They give a
`DeprecationWarning` that says what to use instead, and will be removed in version 2.0. They
take the same arguments, but count and calculate like 1.0, so
[scores are different](#why-did-my-scores-change).

Python only shows a `DeprecationWarning` for code in `__main__` and in tests. To see all of
them, use `python -W default::DeprecationWarning`.

Python 3.11 or newer is required. There are no dependencies anymore, so NLTK and
its download of CMUdict are no longer needed.

## Imports

These still work:

```python
import textstat
from textstat import textstat
from textstat import flesch_reading_ease
from textstat.textstat import textstatistics
```

These have changed:

| 0.7 | 1.0 |
| --- | --- |
| `from textstat import *`, then `textstat.lix(s)` | `import textstat`. A star import now gives `Text`, `Sentence`, `Word` and the languages, and not `textstat` |
| `type(textstat)()` or `textstat.__class__()`, for separate settings | `from textstat.textstat import textstatistics`, then `textstatistics()` |
| `from textstat.backend import ...` | Removed. It was internal, so use `Text` or the old functions |

## Settings

| 0.7 | 1.0 |
| --- | --- |
| `textstat.set_lang("es")` | `textstat.es.Text(my_string)` |
| `textstat.set_rounding_points(1)` | `text.flesch_reading_ease(rounding=1)`, `text.scores(rounding=1)` |
| `textstat.set_rm_apostrophe(...)` | Not needed. Apostrophes are part of a word. The old function only affects `remove_punctuation` |

Scores are not rounded unless you ask for it.

## Names

| 0.7 | 1.0 |
| --- | --- |
| `lexicon_count` | `text.word_count` |
| `syllable_count` | `text.syllables` |
| `sentence_count`, `letter_count` | `text.sentence_count`, `text.letter_count` |
| `char_count` | `text.character_count` |
| `char_count(s, ignore_spaces=False)` | `len(s)` |
| `avg_sentence_length`, `words_per_sentence` | `text.avg("words", per="sentences")` |
| `avg_syllables_per_word` and others | `text.avg("syllables", per="words")` |
| `polysyllabcount`, `monosyllabcount` | `len(text.polysyllables)`, `len(text.monosyllables)` |
| `long_word_count`, `miniword_count` | `len(text.long_words)`, `len(text.miniwords)` |
| `difficult_words_list` | `text.difficult_words` |
| `difficult_words` | `[w for w in text.difficult_words if w.syllables >= 2]` for the same meaning |
| `is_difficult_word(w)` | `textstat.Word(w).is_difficult` |
| `smog_index` | `text.smog()` |
| `dale_chall_readability_score`, `..._v2` | `text.dale_chall_readability_score()` |
| `text_standard(s)` | `text.text_standard_range()` |
| `text_standard(s, float_output=True)` | `text.text_standard()` |
| `wiener_sachtextformel(s, variant)` | `textstat.de.Text(s).wiener_sachtextformel(variant)` |

`textstat.__version__` is now a string, such as `"1.0.0"`, instead of a tuple.

If you used an alpha version of 1.0: `text.word_count` is now a number. The `Counter` is
`text.word_frequencies`.

## Why did my scores change?

Expect small differences in every score, because words, sentences and syllables are
counted more accurately. In 0.7:

- "Dr. Smith" and "3.5 percent" ended a sentence
- sentences of one or two words were ignored
- syllables of words that aren't in CMUdict, and of all other languages, were counted by
  where a word can be hyphenated, which is usually too low

Larger differences:

| Formula | Change |
| --- | --- |
| `reading_time` | `text.reading_time` is in **milliseconds**. The old function still returns seconds. It uses the complete model of Demberg and Keller, and not only its 14.69 ms per character, so times are about five times longer and more realistic. English only |
| `dale_chall_readability_score` | Follows the rules and the word list of the paper. Regular forms of easy words ("cats", "walked") are no longer difficult, so scores are lower |
| `spache_readability` | Uses Dale's list of 769 easy words instead of the Dale-Chall list of 3,000. Scores are higher |
| `gunning_fog` | Follows Gunning's definition of complex words. In 0.7, words on the Dale-Chall list were never complex |
| `coleman_liau_index` | Uses the published coefficient, 0.0588 instead of 0.058 |
| `text_standard` | A Flesch reading ease of 100 or higher counts as grade 5. In 0.7 it counted as grade 13 |
| `szigriszt_pazos` | Uses the published constant, 206.835 instead of 206.84 |
| `gulpease_index` | Counts letters, as published, instead of letters and punctuation |
| `osman` | Counts short and long vowels from the diacritics. In 0.7 they were never recognised. Complex words have more than four syllables, as published |

## Formulas for other languages

In 0.7, any formula could be used after any `set_lang`. If the language had no
coefficients, the English ones were used. Now a language only has the formulas that were
made for it. See [formulas.md](formulas.md). The old functions still use the English formula,
with a warning.

`set_lang` raises a `ValueError` for a language that isn't in `textstat.languages`. In 0.7,
other languages that Pyphen has were also accepted.

`textstat.es.Text` has no `difficult_words`. The list of 0.7 had the 20,000 most common words,
was not from a readability paper, and no Spanish formula uses it. The old functions now use
the English list for Spanish too, with a warning.

`textstat.es.Text(...).flesch_reading_ease()` still works, and is the same as
`fernandez_huerta()`.
