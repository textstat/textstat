from __future__ import annotations

from typing import TYPE_CHECKING

from textstat.citation import BookSource, JournalSource, citeable
from textstat.formula import formula

if TYPE_CHECKING:  # pragma: no cover
    from .stats import Stats as _Base
else:
    _Base = object


class Lix(_Base):
    """The LIX and RIX formulas, for a language's Text class to opt in to.

    They only use word and sentence length, and were designed to compare texts
    across European languages.
    """

    @citeable(
        authors=["Björnsson, C. H."],
        title="Läsbarhet",
        year=1968,
        language="sv",
        source=BookSource(publisher="Liber"),
    )
    @formula
    def lix(self) -> float:
        """Calculate LIX (läsbarhetsindex).

        The average sentence length plus the percentage of words with more than
        six letters. Below 30 is very easy, and above 60 is very difficult.
        """
        return self.avg("words", per="sentences") + 100 * self.avg(
            "long_words", per="words"
        )

    @citeable(
        authors=["Anderson, Jonathan"],
        title="Lix and rix: Variations on a little-known readability index",
        year=1983,
        source=JournalSource(
            name="Journal of Reading", volume=26, issue=6, pages="490-496"
        ),
    )
    @formula
    def rix(self) -> float:
        """Calculate RIX, the number of words with more than six letters per sentence.

        Below 0.2 is US grade 1, and 7.2 or above is college level.
        """
        return self.avg("long_words", per="sentences")
