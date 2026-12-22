from textstat import core
from textstat.es import mixins
from textstat.es.word import Word


class Sentence(core.Sentence, mixins.Span):
    """A Spanish sentence."""

    word_class = Word

    abbreviations = frozenset(
        """
        sr sra srta sres dr dra d dña prof profa lic ing arq gral cap ud uds vd vds
        fray sto sta p.ej ej cf vs av avda
        """.split()
    )
    final_abbreviations = frozenset("etc s.a s.l cía ltda jr".split())
    numeric_abbreviations = frozenset(
        """
        n no núm nº p pp pág págs art cap vol fig tel
        ene feb mar abr may jun jul ago sep sept oct nov dic
        """.split()
    )
