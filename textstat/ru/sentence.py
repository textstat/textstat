from textstat import core
from textstat.ru.word import Word


class Sentence(core.Sentence):
    """A Russian sentence."""

    word_class = Word

    abbreviations = frozenset("г-н г-жа им проф акад св т.е т.к т.н см ср напр".split())
    final_abbreviations = frozenset("т.д т.п др пр гг".split())
    numeric_abbreviations = frozenset(
        "г стр с рис табл п гл ул д кв тыс млн млрд руб янв февр апр авг сент окт нояб дек".split()
    )
