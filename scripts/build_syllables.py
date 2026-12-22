"""Build textstat/en/resources/syllables.txt from the CMU Pronouncing Dictionary.

Usage:
    python scripts/build_syllables.py path/to/cmudict.dict

Get `cmudict.dict` from https://github.com/cmusphinx/cmudict. The phonemes are
dropped, and only the syllable count of the first (primary) pronunciation of each
word is kept. Copy the upstream LICENSE to
`textstat/en/resources/syllables.LICENSE` when updating.
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

OUTPUT = Path(__file__).parent.parent / "textstat/en/resources/syllables.txt"


# Entries that are wrong, checked against a dictionary
CORRECTIONS = {"circumference": 4}


def count_syllables(word: str, phonemes: list[str]) -> int:
    # Vowel phonemes, and only those, end in a stress digit.
    count = sum(phoneme[-1].isdigit() for phoneme in phonemes)

    # CMUdict writes the vowel of "fire" and "our" as two phonemes, but dictionaries
    # give those words one syllable. "flower" and "higher" do have two.
    split_vowels = re.findall(r"A[YW]\d ER0", " ".join(phonemes))
    spelled_as_one = re.findall(r"ire|our|iring", word)
    count -= min(len(split_vowels), len(spelled_as_one))

    return CORRECTIONS.get(word, count)


def main(source: str) -> None:
    by_count: dict[int, list[str]] = defaultdict(list)

    for line in Path(source).read_text(encoding="utf-8").splitlines():
        word, *phonemes = line.split("#")[0].split()

        # Alternate pronunciations look like "word(2)". Entries without letters
        # are of no use here.
        if word.endswith(")") or not re.search(r"[a-z]", word):
            continue

        if count := count_syllables(word, phonemes):
            by_count[count].append(word)

    # One line per syllable count, so the line number is the number of syllables.
    lines = [" ".join(sorted(by_count[n])) for n in range(1, max(by_count) + 1)]
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{sum(map(len, by_count.values()))} words -> {OUTPUT}")


if __name__ == "__main__":
    main(sys.argv[1])
