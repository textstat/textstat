from __future__ import annotations

import re

from ..utils._typed_cache import typed_cache
from ._count_words import count_words


# Include the Arabic question mark and fullwidth equivalents of .!?
_SENTENCE_END = r".!?\u061f\uff0e\uff01\uff1f"
_SENTENCE_RE = re.compile(rf"\b[^{_SENTENCE_END}]+[{_SENTENCE_END}]*")


@typed_cache
def count_sentences(text: str) -> int:
    """Count the sentences of the text.

    Parameters
    ----------
    text : str
        A text string.

    Returns
    -------
    int
        Sentence count, 0 for empty text and otherwise at least 1.

    """
    if len(text) == 0:
        return 0

    ignore_count = 0
    sentences = _SENTENCE_RE.findall(text)
    for sentence in sentences:
        if count_words(sentence) <= 2:
            ignore_count += 1
    return max(1, len(sentences) - ignore_count)
