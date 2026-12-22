# Formulas

Every formula is a method of `Text`. All of them:

- return 0.0 for a text without words
- take an optional `rounding`, the number of decimal places
- use the whole text, except where noted

`Text.formulas()` lists the formulas of a language, and `text.scores()` calculates them.
`Text.<formula>.cite()` gives the paper.

## English

| Formula | Score | Notes |
| --- | --- | --- |
| `flesch_reading_ease` | 0-100, higher is easier | |
| `flesch_kincaid_grade` | US grade | |
| `smog` | years of education | Warns if the text has fewer than 30 sentences |
| `smog_grade` | years of education | The simplified equation, for use by hand |
| `coleman_liau_index` | US grade | |
| `automated_readability_index` | US grade | |
| `linsear_write_formula` | US grade | Only uses the first 100 words |
| `gunning_fog` | years of education | See complex words below |
| `dale_chall_readability_score` | 4.9 or lower is grade 4, 10 or higher is college graduate | The formula of 1948 |
| `new_dale_chall_readability_score` | cloze score, **higher is easier** | The formula of 1995. **Not verified**, see below |
| `spache_readability` | US grade, up to 4 | **Not verified**, see below |
| `mcalpine_eflaw` | 20 or lower is very easy, 30 or higher is very confusing | For learners of English |
| `lix` | below 30 is very easy, above 60 is very difficult | |
| `rix` | 7.2 or higher is college level | |
| `text_standard` | US grade, 1-18 | The most common grade of the formulas above. Not published |

`text.reading_time` estimates how long it takes to read the text, in milliseconds.

## Other languages

| Language | Formulas |
| --- | --- |
| Arabic (`ar`) | `osman` |
| Dutch (`nl`) | `flesch_reading_ease` (Douma), `lix`, `rix` |
| French (`fr`) | `flesch_reading_ease` (Kandel and Moles), `lix`, `rix` |
| German (`de`) | `flesch_reading_ease` (Amstad), `wiener_sachtextformel`, `lix`, `rix` |
| Hungarian (`hu`) | `flesch_reading_ease`, `gunning_fog`, `lix`, `rix` |
| Italian (`it`) | `flesch_reading_ease` (Flesch-Vacca), `gulpease_index`, `lix`, `rix` |
| Polish (`pl`) | `gunning_fog`, `lix`, `rix` |
| Russian (`ru`) | `flesch_reading_ease` (Oborneva), `lix`, `rix` |
| Spanish (`es`) | `fernandez_huerta` (also `flesch_reading_ease`), `szigriszt_pazos`, `gutierrez_polini`, `crawford`, `lix`, `rix` |

The source of the Hungarian formulas is not known, so they can't be cited.

## How things are counted

**Words** can contain hyphens and apostrophes. Acronyms with periods ("U.S.A.") and numbers
("3.5") are one word.

**Sentences** end at `.`, `!`, `?` or `…`, unless the period belongs to an abbreviation, an
acronym, initials or a number. Text at the end without punctuation is also a sentence.
Line breaks don't end a sentence. Capital letters are ambiguous after some periods: "in the
U.S. He left" is counted as one sentence, because it looks the same as "the U.S. Army".

**Syllables** of English words come from the CMU Pronouncing Dictionary. If a word has
more than one pronunciation, the first counts. Other words are estimated from their
spelling, which is right for about 94% of ordinary words. Other languages count vowels and
diphthongs, by the spelling rules of the language.

**Difficult words** (`Word.is_difficult`) follow
[Dale and Chall (1948)](https://archive.org/details/sim_educational-research-bulletin_1948-02-17_27_2),
pages 38 to 54. They are not on the list of 3,000 familiar words, and not a regular form of
one: plurals, possessives, -s, -ing, -ed, -n, -ly, and -er and -est of adjectives. There are
two differences from the paper:

- Names of persons and places should be familiar, but textstat can't recognise them. Texts
  with many names score higher than they should.
- The paper doesn't say which words are adjectives, so textstat has its own list of them.

**Complex words** (`Word.is_complex`) have three or more syllables. Hyphenated words don't
count if their parts are short, and neither do words that only reach three syllables with
-ed or -es. Gunning also excludes names, but textstat can't recognise them.

## Not verified

These formulas have the published coefficients, but we have not seen how the authors count
difficult words:

- `spache_readability` uses the 769 easy words of
  [Dale (1931)](https://archive.org/details/sim_educational-research-bulletin_1931-12-09_10_18),
  pages 484 to 487, with the rules of Dale and Chall. A word that is repeated counts once.
  Spache (1953) may have other rules.
- `new_dale_chall_readability_score` uses the list and rules of 1948. The book of 1995 may
  have others.

If you have access to one of these, please open an issue.
