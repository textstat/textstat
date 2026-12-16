from __future__ import annotations

from ..utils._typed_cache import typed_cache


@typed_cache
def count_letters(text: str) -> int:
    """Count letters in a text. Spaces are ignored.

    Parameters
    ----------
    text : str
        A text string.

    Returns
    -------
    int
        The number of letters in text.

    """
    # Match the Unicode word characters kept after stripping spaces and punctuation.
    return sum(map(str.isalnum, text)) + text.count("_")
