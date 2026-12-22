import pytest

from textstat.en.word import Word


@pytest.mark.parametrize(
    "word,syllables",
    [
        ("solve", 1),
        ("drive", 1),
        ("float", 1),
        ("maid", 1),
        ("stage", 1),
        ("at", 1),
        ("cave", 1),
        ("hello", 2),
        ("despise", 2),
        ("polite", 2),
        ("frighten", 2),
        ("upset", 2),
        ("manage", 2),
        ("dividend", 3),
        ("communist", 3),
        ("exposure", 3),
        ("occupy", 3),
        ("champion", 3),
        ("addicted", 3),
        ("strikebreaker", 3),
        ("diplomatic", 4),
        ("stereotype", 4),
        ("celebration", 4),
        ("cemetery", 4),
        ("sensitivity", 5),
        ("faeries", 2),
        ("relived", 2),
    ],
)
def test_syllable_count(word, syllables):
    word = Word(word)

    assert word.syllables == syllables


@pytest.mark.parametrize(
    "word,syllables",
    [
        # The first pronunciation, and not the longest
        ("miles", 1),
        # Dictionaries give these one syllable, and CMUdict two
        ("fire", 1),
        ("our", 1),
        ("flower", 2),
        # Hyphens and apostrophes
        ("well-known", 2),
        ("daisy-chain", 3),
        ("can't", 1),
        ("can’t", 1),
        ("didn’t", 2),
        # Acronyms
        ("U.S.A.", 3),
        # Not in the dictionary
        ("twelvemonth", 2),
        ("rampion’s", 3),
        ("blorbing", 2),
        ("zz", 1),
        ("1995", 1),
        ("Miles", 1),
    ],
)
def test_syllable_count_special_cases(word, syllables):
    assert Word(word).syllables == syllables


@pytest.mark.parametrize(
    "word",
    ["the", "The", "cats", "stopped", "bigger", "carried", "happiest"]
    + ["making", "don’t", "mother's", "well-made", "42", "3.5", "1990s", "Mr"],
)
def test_familiar_words(word):
    assert not Word(word).is_difficult


@pytest.mark.parametrize(
    "word", ["rampion", "enchantress", "existence", "whale-cruisers", "Leatherhead"]
)
def test_difficult_words(word):
    assert Word(word).is_difficult


@pytest.mark.parametrize(
    "word,is_complex",
    [
        ("cat", False),
        ("beautiful", True),
        ("completed", False),  # complete has 2 syllables
        ("trespasses", False),
        ("latitudes", True),  # latitude has 3 syllables
        ("complicated", True),
        ("news-telling", False),
        ("semi-automatic", True),
    ],
)
def test_complex_words(word, is_complex):
    assert Word(word).is_complex is is_complex
