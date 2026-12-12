from __future__ import annotations


from ..utils._typed_cache import typed_cache
from ..utils._get_lang_cfg import get_lang_cfg
from ..counts._count_words import count_words
from ..counts._count_syllables import count_syllables
from ..selections._list_words import list_words
from ._words_per_sentence import words_per_sentence


@typed_cache
def gunning_fog(text: str, lang: str) -> float:
    """Calculate the Gunning Fog Index formula.

    Complex words are words with at least the language's `syllable_threshold`
    syllables (3 for English, as defined by Gunning). Unlike Dale-Chall,
    words on the easy-word list are not exempt.

    Parameters
    ----------
    text : str
        A text string.
    lang : str
        The language of the text.

    Returns
    -------
    float
        The Gunning Fog Index for `text`.
    """
    syllable_threshold = int(get_lang_cfg(lang, "syllable_threshold"))
    complex_words = len(
        [w for w in list_words(text) if count_syllables(w, lang) >= syllable_threshold]
    )
    tot_words = count_words(text)

    try:
        per_complex_words = 100 * complex_words / tot_words
    except ZeroDivisionError:
        return 0.0

    return 0.4 * (words_per_sentence(text) + per_complex_words)
