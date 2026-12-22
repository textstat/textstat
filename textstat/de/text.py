from __future__ import annotations

from textstat import core
from textstat.citation import BookSource, citeable
from textstat.de.sentence import Sentence
from textstat.de.word import Word
from textstat.formula import formula


class Text(core.mixins.Lix, core.Text):
    """A German text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Amstad, Toni"],
        title="Wie verständlich sind unsere Zeitungen?",
        year=1978,
        language="de",
        source=BookSource(publisher="Universität Zürich"),
        notes="Dissertation",
    )
    @formula
    def flesch_reading_ease(self) -> float:
        """Calculate the Flesch reading ease with Amstad's coefficients for German.

        Returns a score from 0-100, where higher scores indicate easier readability.
        """
        return (
            180
            - self.avg("words", per="sentences")
            - 58.5 * self.avg("syllables", per="words")
        )

    @citeable(
        authors=["Bamberger, Richard", "Vanecek, Erich"],
        title="Lesen-Verstehen-Lernen-Schreiben",
        year=1984,
        language="de",
        source=BookSource(publisher="Jugend und Volk"),
    )
    @formula
    def wiener_sachtextformel(self, variant: int = 1) -> float:
        """Calculate the Wiener Sachtextformel.

        Returns the school grade that the text is suitable for, from 4 to 15.

        Args:
            variant: Which of the four formulas to use. The fourth is meant for
                determining the grade level.

        Raises:
            ValueError: If the variant isn't an integer from 1 to 4.
        """
        ms = 100 * self.avg("polysyllables", per="words")
        sl = self.avg("words", per="sentences")
        iw = 100 * self.avg("long_words", per="words")
        es = 100 * self.avg("monosyllables", per="words")

        if variant == 1:
            return 0.1935 * ms + 0.1672 * sl + 0.1297 * iw - 0.0327 * es - 0.875
        if variant == 2:
            return 0.2007 * ms + 0.1682 * sl + 0.1373 * iw - 2.779
        if variant == 3:
            return 0.2963 * ms + 0.1905 * sl - 1.1144
        if variant == 4:
            return 0.2744 * ms + 0.2656 * sl - 1.693

        raise ValueError(f"variant must be an integer from 1 to 4, not {variant!r}")
