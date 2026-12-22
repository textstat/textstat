"""Check Dale's list of 769 words against the example that Lorge published with it."""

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

    # Lorge counts "dedicate" with "dedicated", "come" with "coming" (which is on the
    # list) and "highly" with "high". Here, only the ending of the word itself is removed.
    assert hard_words - LORGE_HARD_WORDS == {
        "dedicate",
        "consecrated",
        "come",
        "highly",
    }
    assert LORGE_HARD_WORDS <= hard_words


def test_dale_list_has_the_corrected_misprints():
    words = load_words("textstat.en.resources", "dale_769.txt")

    assert {"pull", "cup", "load", "our", "wood"} <= words
    assert "pul" not in words


def test_both_lists_have_baby():
    assert not Word("baby").is_difficult
    assert not Word("baby").is_spache_difficult
