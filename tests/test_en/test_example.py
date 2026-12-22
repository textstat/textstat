from textstat.en import Text


def test_from_example():
    text = Text.from_example()

    assert text.text.startswith("Alice was beginning to get very tired")
    assert text.word_count == 253


def test_from_example_uses_the_subclass():
    class MyText(Text):
        pass

    assert type(MyText.from_example()) is MyText
