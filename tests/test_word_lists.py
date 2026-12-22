"""Check the word lists, and the rules for familiar words, against the papers.

- Dale (1931), "A Comparison of Two Word Lists"
  https://archive.org/details/sim_educational-research-bulletin_1931-12-09_10_18
- Dale and Chall (1948), "A Formula for Predicting Readability: Instructions"
  https://archive.org/details/sim_educational-research-bulletin_1948-02-17_27_2
- Lorge (1944), "Predicting Readability", which has an example for Dale's list of 1931
  https://files.eric.ed.gov/fulltext/ED506404.pdf
"""

import pytest

from textstat.core.wordlist import load_words
from textstat.en import Text, Word

GETTYSBURG_ADDRESS = """
Four score and seven years ago our fathers brought forth on this continent a new nation,
conceived in Liberty and dedicated to the proposition that all men are created equal. Now
we are engaged in a great civil war, testing whether that nation, or any nation so
conceived and so dedicated, can long endure. We are met on a great battlefield of that
war. We have come to dedicate a portion of that field, as a final resting place for those
who here gave their lives, that that nation might live. It is altogether fitting and
proper that we should do this. But, in a larger sense, we cannot dedicate—we cannot
consecrate—we cannot hallow—this ground. The brave men, living and dead, who struggled
here, have consecrated it, far above our poor power to add or detract. The world will
little note, nor long remember what we say here, but it can never forget what they did
here. It is for us, the living, rather to be dedicated here to the unfinished work which
they who fought here, have thus far, so nobly advanced. It is rather for us to be here
dedicated to the great task remaining before us—that from these honored dead we take
increased devotion to that cause for which they here gave the last full measure of
devotion—that we here highly resolve that these dead shall not have died in vain—that
this nation, under God, shall have a new birth of freedom—and that, government of the
people, by the people, for the people, shall not perish from the earth.
"""

# The 43 hard words that Lorge lists
LORGE_HARD_WORDS = set(
    """
    altogether add advanced battlefield birth continent conceived created civil cannot
    consecrate dedicated detract devotion equal engaged endure forth final fought freedom
    government hallow honored increased liberty nation nobly proposition portion proper
    power perish remaining resolve score sense struggled testing thus task unfinished vain
    """.split()
)


def test_lorge_example():
    text = Text(GETTYSBURG_ADDRESS)
    hard_words = {w.text.lower() for w in text.filter(Word.is_spache_difficult)}

    # Published counts
    assert (text.word_count, text.sentence_count) == (269, 10)
    assert len(LORGE_HARD_WORDS) == 43

    # Lorge counts each group of related words once
    assert hard_words - LORGE_HARD_WORDS == {"dedicate", "consecrated"}
    # Lorge's copy of the list has "fourth", where Dale's has "forth"
    assert LORGE_HARD_WORDS - hard_words == {"forth"}


def test_dale_1931_list():
    words = load_words("textstat.en.resources", "dale_769.txt")

    # "tire (d)" is one of the 769, but two words here
    assert len(words) == 769 + 1
    # On Dale's second list, of words that children don't know
    assert not words & {"able", "enter", "add", "cannot", "during"}


@pytest.mark.parametrize(
    "word",
    # Nouns
    ["boy's", "girls", "churches", "armies", "geese", "owner"]
    # Abbreviations and numbers
    + ["Nov.", "Nov", "U.S.", "A.M.", "P.M.", "1947", "18"]
    # Verbs. The paper has no example for -n
    + ["asks", "asking", "asked", "dropped", "dropping", "grown"]
    # Adjectives and adverbs
    + ["longer", "prettier", "bravest", "red", "redder", "reddest", "American"]
    + ["sandy", "soundly", "golden"],
)
def test_familiar_words_of_dale_and_chall(word):
    assert not Word(word).is_difficult


@pytest.mark.parametrize(
    "word",
    ["oxen", "burner", "Association", "Declaration", "Independence", "Y.M.C.A."]
    + ["C.I.O.", "woolly", "easily", "sharpen", "clippings"]
    + ["treatment", "protection", "preparation"],
)
def test_unfamiliar_words_of_dale_and_chall(word):
    assert Word(word).is_difficult


@pytest.mark.parametrize("name", ["Japan", "Smith", "Austrian"])
def test_names_are_a_known_difference(name):
    """Dale and Chall treat names as familiar, but textstat can't recognise them."""
    assert Word(name).is_difficult
