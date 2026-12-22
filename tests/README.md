# Tests

A readability score depends on many small things: how words are split, how syllables
are counted, and the formula itself. If a score is wrong, it is hard to see why. So
the tests check the basics first, and the formulas separately.

`test_verified_texts.py` uses the texts in `texts/<language>/`. Each one is a file with
a text and its verified counts:

1. `test_counts` compares what textstat counts to the verified counts. If it fails,
   something is **counted** wrong.
2. `test_formulas` calculates every score from the verified counts, and compares it to
   the score that textstat gives. If only this fails, a **formula** is wrong.

Expected scores are never written down, so there are none to copy from the output of the
code.

## Adding a text

Add a file such as `texts/en/my_text.toml`. There is no need to change any code.

```toml
text = """
The quick brown fox jumps over the lazy dog.
"""

[meta]
title = "The quick brown fox"

[statistics]
words = 9
letters = 35        # without punctuation, digits and spaces
characters = 36     # without spaces
sentences = 1
syllables = 11
monosyllables = 7
polysyllables = 0   # 3 or more syllables
long_words = 0      # more than 6 letters
# Only for English:
miniwords = 4       # 3 letters or fewer
difficult_words = 0 # not on the Dale-Chall list
spache_difficult_words = 2 # different words, not on Dale's list of 769 words
complex_words = 0   # polysyllables, without some exceptions. See Word.is_complex
first_100_words_sentences = 1
first_100_words_polysyllables = 0

# Optional: every word with more than one syllable
[syllables]
over = 2
lazy = 2
```

**Count by hand, or with something other than textstat.** Look syllables up in a
dictionary. If textstat gives a different number, find out which one is right. Don't
copy its number.

Some languages need other counts, for example `words_over_3_syllables` for Polish. See
the existing texts.

## Adding a formula

Add it to `FORMULAS` in `test_verified_texts.py`, written out again from the paper.
`test_every_formula_is_tested` fails until you do.
