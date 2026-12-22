import pytest

from textstat.en import Text


@pytest.mark.parametrize(
    "text,sentences",
    [
        (
            "Prices rose 3.5 percent. They fell.",
            ["Prices rose 3.5 percent.", "They fell."],
        ),
        ("Dr. Smith is in. Go in.", ["Dr. Smith is in.", "Go in."]),
        ("Come at 5 p.m. They left.", ["Come at 5 p.m.", "They left."]),
        ("Come at 5 p.m. or later.", ["Come at 5 p.m. or later."]),
        ("The U.S. Army base.", ["The U.S. Army base."]),
        ("By J. K. Rowling. Yes.", ["By J. K. Rowling.", "Yes."]),
        ("He and I. Then you.", ["He and I.", "Then you."]),
        ("Tea, etc. and more.", ["Tea, etc. and more."]),
        ("Tea, etc. Then more.", ["Tea, etc.", "Then more."]),
        ("Tea, etc., and more.", ["Tea, etc., and more."]),
        ("See No. 5. No. Yes.", ["See No. 5.", "No.", "Yes."]),
        ("Visit example.com today.", ["Visit example.com today."]),
        ("Wait... what? No... Yes.", ["Wait... what?", "No...", "Yes."]),
        ("“What?” he asked. “Go!”", ["“What?” he asked.", "“Go!”"]),
        ("1. First. 2. Second.", ["1. First.", "2. Second."]),
        ("i like it. they do too.", ["i like it.", "they do too."]),
        ("No punctuation", ["No punctuation"]),
        ("One. No punctuation", ["One.", "No punctuation"]),
        ("Really?! Yes.", ["Really?!", "Yes."]),
        ("No space.Next one.", ["No space.", "Next one."]),
        ("", []),
        ("...", []),
    ],
)
def test_sentences(text, sentences):
    assert Text(text).sentences == sentences


@pytest.mark.parametrize(
    "text,words",
    [
        ("In the U.S.A. today", ["In", "the", "U.S.A.", "today"]),
        ("3.5 or 1,000.50, ok", ["3.5", "or", "1,000.50", "ok"]),
        ("a well-known fact", ["a", "well-known", "fact"]),
        ("yes--no", ["yes", "no"]),
        ("yes—no", ["yes", "no"]),
        ("I can’t, don't", ["I", "can’t", "don't"]),
        ("the dogs' ‘quoted’ 'words'", ["the", "dogs", "quoted", "words"]),
        ("_emphasis_ and snake_case", ["emphasis", "and", "snake_case"]),
        ("cafe\u0301 au lait", ["cafe\u0301", "au", "lait"]),
        ("- , . !", []),
    ],
)
def test_words(text, words):
    assert Text(text).words == words
