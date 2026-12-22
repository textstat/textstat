from __future__ import annotations

from functools import lru_cache
from importlib import resources


@lru_cache(maxsize=None)
def load_words(package: str, filename: str) -> frozenset[str]:
    """Load a set of words from a package resource with one word per line."""
    file = resources.files(package).joinpath(filename)
    return frozenset(file.read_text(encoding="utf-8").split())
