"""Decorator for readability formulas."""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any, cast


def formula(func: Callable[..., float]) -> Callable[..., float]:
    """Mark a method as a readability formula.

    Gives every formula the same behaviour:

    - The score of a text without words is 0.0, so a formula can divide by the
      number of words or sentences without checking for zero.
    - An optional `rounding` keyword argument rounds the score to that many
      decimal places.
    - The formula is listed by `Text.formulas()`.

    Use it below `@citeable`, so that the citation stays accessible.

    Example:
        ```
        @citeable(authors=["Anderson, J."], title="Lix and rix", year=1983)
        @formula
        def rix(self) -> float:
            return len(self.long_words) / len(self.sentences)
        ```

        >>> text.rix(rounding=1)
        2.3
    """

    @functools.wraps(func)
    def wrapper(self, *args, rounding: int | None = None, **kwargs) -> float:
        score = func(self, *args, **kwargs) if self.words else 0.0
        return score if rounding is None else round(score, rounding)

    cast(Any, wrapper).is_formula = True
    return wrapper
