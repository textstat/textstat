from __future__ import annotations

from textstat import core
from textstat.citation import BookSource, JournalSource, citeable
from textstat.es import mixins
from textstat.es.sentence import Sentence
from textstat.es.word import Word
from textstat.formula import formula


class Text(mixins.Span, core.mixins.Lix, core.Text):
    """A Spanish text."""

    sentence_class = Sentence
    word_class = Word

    @citeable(
        authors=["Fernández Huerta, José"],
        title="Medidas sencillas de lecturabilidad",
        year=1959,
        language="es",
        source=JournalSource(name="Consigna", volume=214, pages="29-32"),
    )
    @formula
    def fernandez_huerta(self) -> float:
        """Calculate the Fernández Huerta readability score.

        An adaptation of the Flesch reading ease. Returns a score from 0-100, where
        higher scores indicate easier readability.
        """
        return (
            206.84
            - 60 * self.avg("syllables", per="words")
            - 1.02 * self.avg("words", per="sentences")
        )

    # The same name as in other languages, so that languages are interchangeable
    flesch_reading_ease = fernandez_huerta

    @citeable(
        authors=["Szigriszt Pazos, Francisco"],
        title="Sistemas predictivos de legibilidad del mensaje escrito: fórmula de "
        "perspicuidad",
        year=1993,
        language="es",
        source=BookSource(publisher="Universidad Complutense de Madrid"),
        notes="Doctoral thesis",
    )
    @formula
    def szigriszt_pazos(self) -> float:
        """Calculate the Szigriszt Pazos perspicuity index.

        An adaptation of the Flesch reading ease. Returns a score from 0-100, where
        higher scores indicate easier readability.
        """
        return (
            206.835
            - 62.3 * self.avg("syllables", per="words")
            - self.avg("words", per="sentences")
        )

    @citeable(
        authors=["Gutiérrez de Polini, Luisa Elena"],
        title="Investigación sobre lectura en Venezuela",
        year=1972,
        language="es",
        source=BookSource(publisher="Ministerio de Educación, Caracas"),
    )
    @formula
    def gutierrez_polini(self) -> float:
        """Calculate the Gutiérrez de Polini comprehensibility score.

        Designed for Spanish, and not an adaptation. Higher scores indicate easier
        readability.
        """
        return (
            95.2
            - 9.7 * self.avg("letters", per="words")
            - 0.35 * self.avg("words", per="sentences")
        )

    @citeable(
        authors=["Crawford, Alan N."],
        title="Fórmula y gráfico para determinar la comprensibilidad de textos de "
        "nivel primario en castellano",
        year=1989,
        language="es",
    )
    @formula
    def crawford(self) -> float:
        """Calculate the Crawford score.

        Returns the years of schooling required to understand the text. Only meant for
        texts for primary school children.
        """
        return (
            -20.5 * self.avg("sentences", per="words")
            + 4.9 * self.avg("syllables", per="words")
            - 3.407
        )
