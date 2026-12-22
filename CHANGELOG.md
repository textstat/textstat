# Changelog

Changes before 1.0 are in the
[changelog of 0.7](https://github.com/textstat/textstat/blob/74d71366f88fe0274363d5318852da0d9b5a0faf/docs/changelog.rst).

## Unreleased

### Added

- Conditions in `filter` can be combined with `&`, `|` and `~`

### Changed

- Properties are only calculated once for each object. `scores` is much faster for long
  texts
- Equal words in a text are the same object
- The error for an unknown language, such as `textstat.xx`, lists the languages

### Fixed

- `and`, `or`, `not` and `3 < Word.length < 6` in `filter` ignored part of the condition.
  Now they raise a `TypeError`

## 1.0.0-rc.1

A rewrite. See the [migration guide](docs/migration.md) for changes since 0.7.

### Added

- `Text`, `Sentence` and `Word` classes, with `filter` and `avg`
- Languages as separate modules: `ar`, `de`, `en`, `es`, `fr`, `hu`, `it`, `nl`, `pl`, `ru`
- Citations for formulas, in five styles
- `scores` and `formulas`, to use every formula of a language
- `new_dale_chall_readability_score`, the formula of 1995
- A command line interface
- Every part can be replaced by subclassing
- `Text.from_example`, an English text to try the library with
- `textstat.__version__`
- Type annotations, for editors and type checkers

### Deprecated

- The functions of 0.7, such as `textstat.flesch_reading_ease(text)`. They still work, and
  warn with what to use instead

### Changed since 1.0.0-alpha.1

- `word_count` and other counts are numbers. The counters are `word_frequencies` and so on
- `stats_full` no longer includes the counts, which were the same as the unique counts
- `dale_chall_readability_score` is the formula of 1948, as in 0.7.
  `dale_chall_readability_score_original` is removed
- `spache_readability` uses Dale's list of 769 easy words
- Difficult words follow the list and the rules of Dale and Chall (1948)
- Formulas return 0.0 for texts without words
- A formula accessed on one text no longer uses another text

### Fixed since 1.0.0-alpha.1

- `smog` added its constant inside the square root
- `linsear_write_formula` used the whole text instead of the first 100 words
- Abbreviations, decimals and missing final punctuation in sentences

### Removed since 1.0.0-alpha.1

- The Spanish list of easy words, which is not from a paper
- The dependencies on `syllables` and `cmudict`, which have the GPL licence
